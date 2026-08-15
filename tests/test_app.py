import pytest

from app import create_app
from database import get_game, save_game
from words import PUZZLES


@pytest.fixture()
def app(tmp_path):
    class OfflineGenerator:
        enabled = False

        def generate(self, theme, difficulty, count):
            return None

    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test",
        "DATABASE": str(tmp_path / "test.db"),
        "PUZZLE_GENERATOR": OfflineGenerator(),
    })


@pytest.fixture()
def client(app):
    return app.test_client()


def start_game(client, **values):
    defaults = {"player": "Ada", "mode": "classic", "difficulty": "easy", "category": "all"}
    return client.post("/start", data=defaults | values)


def test_home_and_start(client):
    home = client.get("/")
    assert home.status_code == 200
    assert b"Add OPENAI_API_KEY to enable" in home.data
    response = start_game(client)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/play")
    page = client.get("/play")
    assert b"Restore the missing vowels" in page.data
    assert b"Puzzle 1 of 10" in page.data


def test_answer_is_not_exposed_in_game_page(client, app):
    start_game(client)
    with client.session_transaction() as session:
        game = get_game(app.config["DATABASE"], session["game_id"])
    answer = game["puzzles"][0]["word"]
    page = client.get("/play").get_data(as_text=True).lower()
    assert answer not in page


def test_correct_answer_scores_and_reveals_learning_notes(client, app):
    start_game(client)
    with client.session_transaction() as session:
        game = get_game(app.config["DATABASE"], session["game_id"])
    response = client.post("/answer", data={"answer": game["puzzles"][0]["word"]}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Beautifully solved" in response.data
    assert b"What it means" in response.data


def test_survival_wrong_answer_loses_life(client, app):
    start_game(client, mode="survival")
    client.post("/answer", data={"answer": "definitely wrong"})
    with client.session_transaction() as session:
        game = get_game(app.config["DATABASE"], session["game_id"])
    assert game["lives"] == 2
    assert game["streak"] == 0


def test_hint_reveals_data_and_decrements_count(client):
    start_game(client)
    response = client.post("/hint", json={"kind": "definition"})
    assert response.status_code == 200
    assert response.json["hints"] == 2
    assert response.json["value"]


def test_start_uses_ai_puzzles_when_generator_succeeds(tmp_path):
    class StubGenerator:
        enabled = True

        def generate(self, theme, difficulty, count):
            assert (theme, difficulty, count) == ("deep ocean", "easy", 10)
            return [puzzle.model_copy(update={"difficulty": "easy"}) for puzzle in PUZZLES[:10]]

    test_app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test",
        "DATABASE": str(tmp_path / "ai.db"),
        "PUZZLE_GENERATOR": StubGenerator(),
    })
    ai_client = test_app.test_client()
    ai_client.post("/start", data={
        "player": "Ada", "mode": "classic", "difficulty": "easy",
        "category": "all", "use_ai": "on", "ai_theme": "deep ocean",
    })

    with ai_client.session_transaction() as session:
        game = get_game(test_app.config["DATABASE"], session["game_id"])
    assert game["puzzle_source"] == "ai"
    assert game["theme"] == "deep ocean"
    assert b"AI puzzle" in ai_client.get("/play").data


def test_start_falls_back_when_ai_generation_fails(tmp_path):
    class StubGenerator:
        enabled = True

        def generate(self, theme, difficulty, count):
            return None

    test_app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test",
        "DATABASE": str(tmp_path / "fallback.db"),
        "PUZZLE_GENERATOR": StubGenerator(),
    })
    fallback_client = test_app.test_client()
    fallback_client.post("/start", data={
        "player": "Ada", "mode": "classic", "difficulty": "easy",
        "category": "all", "use_ai": "on",
    })

    with fallback_client.session_transaction() as session:
        game = get_game(test_app.config["DATABASE"], session["game_id"])
    assert game["puzzle_source"] == "built_in"
