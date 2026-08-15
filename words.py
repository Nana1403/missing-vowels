"""Built-in puzzle collection used without any external service."""

from models import VowelPuzzle


PUZZLES = [
    VowelPuzzle(word="banana", category="food", difficulty="easy", definition="A long curved fruit with yellow skin.", example_sentence="She sliced a banana onto her cereal.", hint="Monkeys are famously fond of it."),
    VowelPuzzle(word="elephant", category="animals", difficulty="easy", definition="A very large mammal with a trunk.", example_sentence="The elephant sprayed water with its trunk.", hint="It has tusks and enormous ears."),
    VowelPuzzle(word="computer", category="technology", difficulty="easy", definition="An electronic machine that processes information.", example_sentence="The computer finished the calculation quickly.", hint="You might use one to code."),
    VowelPuzzle(word="volcano", category="geography", difficulty="easy", definition="A mountain that can erupt with lava.", example_sentence="The dormant volcano towered over the island.", hint="Hot lava can flow from it."),
    VowelPuzzle(word="planet", category="science", difficulty="easy", definition="A large body that travels around a star.", example_sentence="Earth is the third planet from the Sun.", hint="Earth is one."),
    VowelPuzzle(word="penguin", category="animals", difficulty="medium", definition="A flightless seabird of the Southern Hemisphere.", example_sentence="The penguin waddled across the ice.", hint="A black-and-white bird that swims."),
    VowelPuzzle(word="avocado", category="food", difficulty="medium", definition="A green fruit with creamy flesh and a large pit.", example_sentence="We mashed an avocado for the toast.", hint="The main ingredient in guacamole."),
    VowelPuzzle(word="algorithm", category="technology", difficulty="medium", definition="A step-by-step process for solving a problem.", example_sentence="The search algorithm found the result.", hint="Programmers design this sequence of instructions."),
    VowelPuzzle(word="ecosystem", category="science", difficulty="medium", definition="A community of organisms and their environment.", example_sentence="The pond supports a diverse ecosystem.", hint="Living things interacting with their surroundings."),
    VowelPuzzle(word="peninsula", category="geography", difficulty="medium", definition="Land almost surrounded by water.", example_sentence="They explored the rocky peninsula by bicycle.", hint="It is connected to the mainland on one side."),
    VowelPuzzle(word="chameleon", category="animals", difficulty="hard", definition="A lizard known for changing color and moving its eyes independently.", example_sentence="The chameleon blended into the leafy branch.", hint="This reptile is a master of camouflage."),
    VowelPuzzle(word="photosynthesis", category="biology", difficulty="hard", definition="The process plants use to turn light into chemical energy.", example_sentence="Sunlight provides energy for photosynthesis.", hint="Plants use sunlight, water, and carbon dioxide."),
    VowelPuzzle(word="cryptography", category="technology", difficulty="hard", definition="The practice of protecting information with codes.", example_sentence="Cryptography keeps private messages secure.", hint="It makes readable data secret."),
    VowelPuzzle(word="archipelago", category="geography", difficulty="hard", definition="A group or chain of islands.", example_sentence="The archipelago contains hundreds of small islands.", hint="Hawaii is one example."),
    VowelPuzzle(word="bioluminescence", category="biology", difficulty="hard", definition="Light produced by a living organism.", example_sentence="Bioluminescence made the waves glow blue.", hint="Fireflies and some sea creatures produce this light."),
]

CATEGORIES = sorted({puzzle.category for puzzle in PUZZLES})
