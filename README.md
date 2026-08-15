## 🔤 Missing Vowels

Missing Vowels is a fun word puzzle game where players restore the missing vowels in incomplete words.The game starts with familiar words and gradually introduces longer, less common, and category-specific vocabulary. It helps players practice spelling, recognize word patterns, and expand their vocabulary.

    For example:
    c_mp_t_r → computer
    
## Features

- Classic, Time Attack, Survival, and deterministic Daily modes
- Easy, medium, and hard puzzles across six categories
- Server-side answers and game state backed by SQLite
- Hint, speed, difficulty, and five-word streak scoring
- Persistent leaderboard and responsive keyboard-friendly interface
- Pydantic validation and a built-in offline puzzle collection
- Optional OpenAI-generated themed puzzle sets with automatic offline fallback

## 🎥 Demo Walkthrough

<img src="static/images/demo.gif" width=650>


## 🛠️ Tech Stack

* Python – Game rules, vowel removal, scoring, and answer checking
* Pydantic – Validates words and AI-generated puzzles
* Flask – Handles routes and connects the frontend to Python
* HTML – Builds the game pages
* CSS – Creates the colorful puzzle design
* JavaScript – Controls the timer and live interactions
* SQLite – Stores users, scores, puzzles, and progress
* OpenAI API  – Generates themed words and clues

## 🎮 How to Play

- The game displays a word with its vowels replaced by blanks.
- Type the complete word before the timer runs out.
- Submit the answer to see whether it is correct.
- Earn points for correct answers and build a streak.
- Complete the round before losing all your lives.


## 🤖 How AI Is Used

OpenAI creates new themed puzzles with a word, category, difficulty, definition, example sentence, and optional hint. Pydantic checks every puzzle before it enters the game. Python handles vowel removal, answer checking, scores, streaks, hints, and lives. If the AI is unavailable or returns invalid content, the game automatically uses its built-in word collection.

## Optional OpenAI generation

Copy `.env.example` to `.env` and add your API key:

```bash
cp .env.example .env
```
Set `OPENAI_API_KEY` and start the app. The default model is `gpt-5.6-luna`, but you can change it using `OPENAI_MODE`. When AI is enabled, players can choose a custom theme for non-Daily games. The AI generates structured puzzles, and Pydantic checks that they are complete, unique, and valid. Python removes the vowels and checks players’ answers. If the AI is unavailable or returns an invalid puzzle, the game automatically uses built-in puzzles instead.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask --app app run --debug
```

Open <http://127.0.0.1:5000>. Optionally copy `.env.example` to `.env` and export the secret before launching.

## Tests

```bash
pytest -q
```

## Future Ideas

* Multiplayer speed battles
* Custom vocabulary lists for teachers
* pload words from class notes
* Support for multiple languages
* Biology, technology, and SAT word packs
* Spaced-repetition practice for missed words
* Picture clues for younger players
* Weekly leaderboards and tournaments
* Progress charts showing spelling improvement

## 📄 License

This project is available for educational and personal use. 
