"""Small SQLite persistence layer for games and high scores."""

import json
import sqlite3
from pathlib import Path
from uuid import uuid4


def connect(path: str) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with connect(path) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS games (
                id TEXT PRIMARY KEY,
                state TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player TEXT NOT NULL,
                score INTEGER NOT NULL,
                mode TEXT NOT NULL,
                played_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)


def create_game(path: str, state: dict) -> str:
    game_id = uuid4().hex
    with connect(path) as db:
        db.execute("INSERT INTO games (id, state) VALUES (?, ?)", (game_id, json.dumps(state)))
    return game_id


def get_game(path: str, game_id: str | None) -> dict | None:
    if not game_id:
        return None
    with connect(path) as db:
        row = db.execute("SELECT state FROM games WHERE id = ?", (game_id,)).fetchone()
    return json.loads(row["state"]) if row else None


def save_game(path: str, game_id: str, state: dict) -> None:
    with connect(path) as db:
        db.execute("UPDATE games SET state = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (json.dumps(state), game_id))


def save_score(path: str, player: str, score: int, mode: str) -> None:
    with connect(path) as db:
        db.execute("INSERT INTO scores (player, score, mode) VALUES (?, ?, ?)", (player[:24] or "Player", score, mode))


def leaderboard(path: str, limit: int = 5) -> list[dict]:
    with connect(path) as db:
        rows = db.execute("SELECT player, score, mode FROM scores ORDER BY score DESC, played_at ASC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in rows]
