from types import SimpleNamespace

from ai_generator import AIPuzzleGenerator
from models import PuzzleBatch, VowelPuzzle


def puzzle(word: str = "nebula") -> VowelPuzzle:
    return VowelPuzzle(
        word=word,
        category="astronomy",
        difficulty="medium",
        definition="A cloud of gas and dust in space.",
        example_sentence=f"The {word} glowed through the telescope.",
        hint="A colorful cloud between the stars.",
    )


def test_generator_uses_responses_api_and_returns_validated_puzzles():
    calls = {}

    class FakeResponses:
        def parse(self, **kwargs):
            calls.update(kwargs)
            return SimpleNamespace(output_parsed=PuzzleBatch(puzzles=[puzzle()]))

    class FakeClient:
        responses = FakeResponses()

    generator = AIPuzzleGenerator(api_key="test-key", client_factory=lambda **kwargs: FakeClient())
    generated = generator.generate("astronomy", "medium", 1)

    assert generated == [puzzle()]
    assert calls["text_format"] is PuzzleBatch
    assert calls["model"] == "gpt-5.6-luna"


def test_generator_returns_none_when_api_fails():
    class BrokenResponses:
        def parse(self, **kwargs):
            raise TimeoutError("offline")

    client = SimpleNamespace(responses=BrokenResponses())
    generator = AIPuzzleGenerator(api_key="test-key", client_factory=lambda **kwargs: client)

    assert generator.generate("food", "easy", 3) is None


def test_generator_is_disabled_without_api_key():
    generator = AIPuzzleGenerator(api_key="")
    assert not generator.enabled
    assert generator.generate("animals", "easy", 2) is None
