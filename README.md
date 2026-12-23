# IITG.ai Square One — Submission

## Candidate Details

- **Candidate Name:** Arrya Das
- **Roll Number:** `[Enter Your Roll Number]`

## Project Overview

This repository contains my solutions for both tasks of the IITG.ai Square One challenge.

The project explores two different applications of chess and artificial intelligence:

1. **Task 1 — Chess Elo Prediction:** Predicting the Elo ratings of White and Black players using information extracted from chess game records.
2. **Task 2 — Chess Bot:** Building a chess-playing program that selects legal and strategically useful moves within a limited amount of time.

The main focus of my work is Task 1, where I developed a machine learning pipeline to understand chess games and estimate player ratings from their game data.

---

# Task 1 — Chess Elo Prediction

## Objective

The goal of Task 1 is to predict the Elo ratings of both players in a chess game using the information available in the game record.

Instead of relying on player identities or external rating databases, the solution learns patterns from the supplied chess game data.

## Approach

My solution follows a complete machine learning pipeline:

**1. Data Exploration and Cleaning**

I first examined the training and test datasets to understand their structure and identify data-quality issues.

Some ratings were stored as text, certain values contained question marks, and some records had missing or inconsistent information.

I cleaned the target ratings, handled invalid values, and normalized metadata such as game results and time controls.

**2. Chess Feature Engineering**

A chess game contains much more information than just its final result.

I extracted features from the available UCI and SAN move sequences, including:

- Total number of moves played.
- Number of captures and checks.
- Checkmate occurrences.
- Kingside and queenside castling.
- Pawn and piece movement patterns.
- Promotions.
- Separate activity statistics for White and Black.
- Early-game activity and move-count consistency.

I also used `python-chess` to replay valid UCI move sequences on a chessboard. This allowed the program to identify chess events using actual board positions rather than relying only on text patterns.

**3. Model Training**

I trained two separate CatBoost regression models:

- One model predicts `white_elo`.
- Another model predicts `black_elo`.

The models learn relationships between the extracted game features and the corresponding player ratings.

**4. Validation**

I used Mean Absolute Error (MAE) to evaluate prediction accuracy.

To reduce data leakage, I used `GroupShuffleSplit` with `game_id` as the grouping variable. This ensures that records belonging to the same game do not appear in both the training and validation sets.

I also compared the CatBoost models against a simple median-prediction baseline.

**5. Final Predictions**

After validation, I retrained the models using all valid training records.

The final models generated White and Black Elo predictions for the test games. These predictions were then mapped to the IDs in `sample_submission.csv` to create the required `submission.csv` file.

## Technology Used

- Python
- Pandas and NumPy
- Scikit-learn
- CatBoost
- Matplotlib and Seaborn
- python-chess
- Jupyter Notebook

## Data Sources

The models use the competition-provided training and test CSV files.

No external player-rating lookup, online rating database, or external PGN archive matching is used.

---

# Task 2 — Chess Bot

## Objective

The goal of Task 2 is to create a chess bot that receives a chess position in FEN format and returns a legal move in UCI format.

## Approach

I implemented a search-based chess bot using classical game-search techniques.

The bot evaluates possible moves and searches ahead to choose a promising move.

Its main components are:

- **Move Generation:** Uses `python-chess` to parse positions and obtain legal moves.
- **Position Evaluation:** Evaluates material, piece-square positions, bishop pairs, and castling rights.
- **Negamax Search:** Searches possible future positions from the current player's perspective.
- **Alpha-Beta Pruning:** Avoids exploring branches that cannot improve the current decision.
- **Move Ordering:** Searches promising moves earlier to make the search more efficient.
- **Quiescence Search:** Extends the search in tactically unstable positions, especially around captures.
- **Transposition Table:** Temporarily stores search results to avoid repeating calculations.
- **Iterative Deepening:** Searches progressively deeper while respecting the time limit.

The bot uses a handcrafted evaluation function and does not require a trained neural network.

## Technology Used

- Python
- python-chess

## Testing

The bot was tested on different chess positions, including opening, middlegame, endgame, castling, en passant, and promotion positions.

It was also tested against local baseline opponents, including random, greedy, and minimax bots.

The local tests checked move legality, execution time, and match performance. Docker validation and official tournament evaluation remain separate validation steps.

---

# Overall Summary

Task 1 focuses on **learning from chess game data to predict player strength**, while Task 2 focuses on **using search and evaluation algorithms to make chess decisions**.

Together, these tasks helped me explore two different approaches to artificial intelligence:

- Data-driven machine learning through feature engineering and regression.
- Decision-making through game-tree search, evaluation functions, and pruning.

Both solutions were developed in Python, with an emphasis on reproducibility, testing, and following the respective task requirements.