# Flashcard Learning App

A desktop flashcard revision app built with Python, Tkinter (GUI) and SQLite. It was built as an A-Level Computer Science project.

## Features
- **User accounts:** register, log in, and change your username or password
- **Decks and sub-decks:** organise flashcards by topic, and rename or delete them
- **Flashcards:** add, edit, delete and search cards by question
- **Revision mode:** cards are shuffled each session, and you rate your confidence on each one (cards start as Red)
- **Daily leaderboard:** each card you revise adds to your score for the day, and scores are ranked highest first
- **Validation:** invalid input is caught and shown as an error message instead of crashing the app

## Algorithms (implemented from scratch)
- **Merge sort**, O(n log n): sorts decks by name (A–Z or Z–A) or by last used, and ranks the leaderboard by score
- **Binary search**, O(log n): finds a card by its question in a sorted list
- **Fisher–Yates shuffle:** randomises the order of cards for revision

## Structure
The program separates the database functions (users, decks, sub-decks, cards, leaderboard) from the `FlashcardApp` class, which holds the Tkinter screens. This keeps the GUI code independent of the database code.

## How to run
1. Install Python 3 (Tkinter comes with it).
2. Download `main.py`.
3. Run: `python main.py`

The SQLite database (`flashcards.db`) is created automatically on first run, in the folder you run it from.

## Known limitations
- Passwords are currently stored as plain text. A planned improvement is to store salted hashes instead.
- Passwords must be at least 7 characters.

## Tech
Python 3 · Tkinter · SQLite (`sqlite3` module)
