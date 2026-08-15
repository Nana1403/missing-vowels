"""Flask application for Missing Vowels."""

import os
import random
import time
from datetime import date
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from pydantic import ValidationError

from ai_generator import AIPuzzleGenerator
from database import create_game, get_game, init_db, leaderboard, save_game, save_score
from game import DIFFICULTY, MODES, check_answer, hide_vowels, reveal_vowel, score_answer
from models import AnswerSubmission
from words import CATEGORIES, PUZZLES


BASE_DIR = Path(__file__).resolve().parent

try:
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-me"),
        DATABASE=str(BASE_DIR / "data" / "missing_vowels.db"),
    )
    if test_config:
        app.config.update(test_config)
    init_db(app.config["DATABASE"])
    puzzle_generator = app.config.get("PUZZLE_GENERATOR") or AIPuzzleGenerator()

    def state() -> dict | None:
        return get_game(app.config["DATABASE"], session.get("game_id"))

    def persist(game: dict) -> None:
        save_game(app.config["DATABASE"], session["game_id"], game)

    def public_puzzle(game: dict) -> dict:
        puzzle = game["puzzles"][game["index"]]
        return {
            "masked": game["masked"],
            "difficulty": puzzle["difficulty"],
            "category": puzzle["category"] if puzzle["difficulty"] != "hard" or game["category_revealed"] else None,
            "number": game["index"] + 1,
        }

    def finish(game: dict) -> None:
        if not game.get("saved"):
            save_score(app.config["DATABASE"], game["player"], game["score"], game["mode"])
            game["saved"] = True
            persist(game)

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            categories=CATEGORIES,
            leaderboard=leaderboard(app.config["DATABASE"]),
            ai_available=puzzle_generator.enabled,
        )

    @app.post("/start")
    def start():
        difficulty = request.form.get("difficulty", "easy")
        mode = request.form.get("mode", "classic")
        category = request.form.get("category", "all")
        if difficulty not in DIFFICULTY:
            difficulty = "easy"
        if mode not in MODES:
            mode = "classic"
        if category not in CATEGORIES and category != "all":
            category = "all"

        rng = random.Random(date.today().isoformat()) if mode == "daily" else random.SystemRandom()
        target_count = 5 if mode == "daily" else 10
        custom_theme = " ".join(request.form.get("ai_theme", "").split())[:50]
        theme = custom_theme or (category if category != "all" else "general knowledge")
        wants_ai = request.form.get("use_ai") == "on" and mode != "daily"
        generated = puzzle_generator.generate(theme, difficulty, target_count) if wants_ai else None

        if generated:
            selected = generated
            puzzle_source = "ai"
        else:
            pool = [p for p in PUZZLES if (category == "all" or p.category == category) and p.difficulty == difficulty]
            if len(pool) < target_count:
                pool = [p for p in PUZZLES if category == "all" or p.category == category]
            count = min(target_count, len(pool))
            selected = rng.sample(pool, k=count)
            puzzle_source = "built_in"
        if not selected:
            return redirect(url_for("index"))
        now = time.time()
        game = {
            "player": request.form.get("player", "Player").strip()[:24] or "Player",
            "mode": mode,
            "difficulty": difficulty,
            "puzzle_source": puzzle_source,
            "theme": theme,
            "puzzles": [p.model_dump() for p in selected],
            "index": 0, "score": 0, "streak": 0, "best_streak": 0,
            "lives": 3, "hints": DIFFICULTY[difficulty]["hints"], "used_hint": False,
            "masked": hide_vowels(selected[0].word, difficulty == "hard"),
            "category_revealed": False, "round_started": now, "feedback": None, "saved": False,
            "deadline": now + (60 if mode == "time_attack" else DIFFICULTY[difficulty]["seconds"]),
        }
        session["game_id"] = create_game(app.config["DATABASE"], game)
        return redirect(url_for("play"))

    @app.get("/play")
    def play():
        game = state()
        if not game:
            return redirect(url_for("index"))
        if game.get("finished"):
            return redirect(url_for("results"))
        return render_template("game.html", game=game, puzzle=public_puzzle(game), seconds=max(0, int(game["deadline"] - time.time())))

    @app.post("/answer")
    def answer():
        game = state()
        if not game or game.get("finished"):
            return redirect(url_for("index"))
        puzzle = game["puzzles"][game["index"]]
        try:
            submitted = AnswerSubmission(answer=request.form.get("answer", ""))
        except ValidationError:
            game["feedback"] = {"kind": "error", "message": "Type a word before submitting."}
            persist(game)
            return redirect(url_for("play"))

        elapsed = time.time() - game["round_started"]
        correct = check_answer(submitted.answer, puzzle["word"])
        if correct:
            game["streak"] += 1
            game["best_streak"] = max(game["best_streak"], game["streak"])
            points, bonuses = score_answer(puzzle["difficulty"], game["streak"], elapsed, game["used_hint"])
            game["score"] += points
            game["feedback"] = {"kind": "success", "message": f"Brilliant! +{points} points", "bonuses": bonuses}
        else:
            game["streak"] = 0
            if game["mode"] == "survival":
                game["lives"] -= 1
            game["feedback"] = {"kind": "error", "message": "Not quite — take a look at the answer."}
        game["last_result"] = {"correct": correct, "answer": puzzle["word"], "definition": puzzle["definition"], "example": puzzle["example_sentence"]}
        persist(game)
        return redirect(url_for("round_result"))

    @app.get("/round")
    def round_result():
        game = state()
        if not game or not game.get("last_result"):
            return redirect(url_for("play"))
        return render_template("round.html", game=game, result=game["last_result"], feedback=game["feedback"])

    @app.post("/next")
    def next_round():
        game = state()
        if not game:
            return redirect(url_for("index"))
        game["index"] += 1
        if game["index"] >= len(game["puzzles"]) or game["lives"] <= 0 or (game["mode"] == "time_attack" and time.time() >= game["deadline"]):
            game["finished"] = True
            persist(game)
            return redirect(url_for("results"))
        puzzle = game["puzzles"][game["index"]]
        game.update(masked=hide_vowels(puzzle["word"], game["difficulty"] == "hard"), category_revealed=False, used_hint=False, round_started=time.time(), feedback=None, last_result=None)
        if game["mode"] != "time_attack":
            game["deadline"] = time.time() + DIFFICULTY[puzzle["difficulty"]]["seconds"]
        persist(game)
        return redirect(url_for("play"))

    @app.post("/hint")
    def hint():
        game = state()
        if not game or game["hints"] <= 0:
            return jsonify({"error": "No hints left."}), 400
        kind = request.json.get("kind", "vowel") if request.is_json else "vowel"
        puzzle = game["puzzles"][game["index"]]
        game["hints"] -= 1
        game["used_hint"] = True
        if kind == "category":
            game["category_revealed"] = True
            value = puzzle["category"].title()
        elif kind == "definition":
            value = puzzle["definition"]
        else:
            game["masked"] = reveal_vowel(game["masked"], puzzle["word"])
            value = game["masked"]
        persist(game)
        return jsonify({"kind": kind, "value": value, "hints": game["hints"]})

    @app.post("/timeout")
    def timeout():
        game = state()
        if not game:
            return jsonify({"next": url_for("index")}), 400
        if time.time() >= game["deadline"] - 1:
            puzzle = game["puzzles"][game["index"]]
            if game["mode"] == "survival":
                game["lives"] -= 1
            game["streak"] = 0
            game["feedback"] = {"kind": "error", "message": "Time's up!"}
            game["last_result"] = {"correct": False, "answer": puzzle["word"], "definition": puzzle["definition"], "example": puzzle["example_sentence"]}
            persist(game)
        return jsonify({"next": url_for("round_result")})

    @app.get("/results")
    def results():
        game = state()
        if not game:
            return redirect(url_for("index"))
        game["finished"] = True
        persist(game)
        finish(game)
        return render_template("results.html", game=game, leaderboard=leaderboard(app.config["DATABASE"]))

    @app.post("/reset")
    def reset():
        session.pop("game_id", None)
        return redirect(url_for("index"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
