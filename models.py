"""Validated domain models for Missing Vowels."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


Difficulty = Literal["easy", "medium", "hard"]


class VowelPuzzle(BaseModel):
    model_config = ConfigDict(extra="forbid")

    word: str = Field(min_length=2, max_length=40)
    category: str = Field(min_length=2, max_length=30)
    difficulty: Difficulty
    definition: str = Field(min_length=5, max_length=180)
    example_sentence: str = Field(min_length=5, max_length=220)
    hint: str | None = Field(default=None, max_length=120)

    @field_validator("word")
    @classmethod
    def validate_word(cls, value: str) -> str:
        value = " ".join(value.strip().lower().split())
        if not all(character.isalpha() or character in " -'" for character in value):
            raise ValueError("Words may only contain letters, spaces, apostrophes, and hyphens.")
        if not any(character in "aeiou" for character in value):
            raise ValueError("A puzzle word must contain a vowel.")
        return value

    @field_validator("category", "definition", "example_sentence", "hint")
    @classmethod
    def trim_text(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @model_validator(mode="after")
    def validate_example_uses_word(self) -> "VowelPuzzle":
        if self.word.casefold() not in self.example_sentence.casefold():
            raise ValueError("The example sentence must contain the complete word.")
        return self


class PuzzleBatch(BaseModel):
    """Structured batch returned by the OpenAI API."""

    model_config = ConfigDict(extra="forbid")

    puzzles: list[VowelPuzzle] = Field(min_length=1, max_length=10)

    @model_validator(mode="after")
    def validate_unique_words(self) -> "PuzzleBatch":
        words = [puzzle.word.casefold() for puzzle in self.puzzles]
        if len(words) != len(set(words)):
            raise ValueError("Generated puzzle words must be unique.")
        return self


class AnswerSubmission(BaseModel):
    answer: str = Field(min_length=1, max_length=60)

    @field_validator("answer")
    @classmethod
    def clean_answer(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("An answer is required.")
        return value
