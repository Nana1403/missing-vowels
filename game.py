"""Pure Missing Vowels game rules."""

import re
import unicodedata


VOWELS = frozenset("aeiouAEIOU")
DIFFICULTY = {
    "easy": {"seconds": 45, "hints": 3},
    "medium": {"seconds": 30, "hints": 2},
    "hard": {"seconds": 20, "hints": 1},
}
MODES = {"classic", "time_attack", "survival", "daily"}


def hide_vowels(word: str, include_y: bool = False) -> str:
    vowels = VOWELS | (frozenset("yY") if include_y else frozenset())
    return "".join("_" if character in vowels else character for character in word)


def normalize_answer(answer: str) -> str:
    normalized = unicodedata.normalize("NFKC", answer).casefold().strip()
    return re.sub(r"\s+", " ", normalized)


def check_answer(answer: str, expected: str) -> bool:
    return normalize_answer(answer) == normalize_answer(expected)


def score_answer(difficulty: str, streak: int, elapsed: float, used_hint: bool) -> tuple[int, list[str]]:
    points = 10
    bonuses: list[str] = []
    if not used_hint:
        points += 5
        bonuses.append("No hint +5")
    else:
        points = max(0, points - 5)
    if streak > 0 and streak % 5 == 0:
        points += 25
        bonuses.append("5-word streak +25")
    if elapsed < 5:
        points += 5
        bonuses.append("Quick solve +5")
    if difficulty == "hard":
        points += 10
        bonuses.append("Hard word +10")
    return points, bonuses


def reveal_vowel(masked: str, word: str) -> str:
    chars = list(masked)
    for index, character in enumerate(chars):
        if character == "_":
            chars[index] = word[index]
            break
    return "".join(chars)
