# Chess Bot – Task 2

## 1. Project Overview

This project is a chess-playing bot that receives a chess position in FEN format and returns one legal move in UCI format.

The main idea is simple: instead of choosing a move randomly, the bot looks ahead at possible moves, checks how the position may develop, evaluates the resulting positions, and chooses the move that appears best.

The bot uses a classical search-based approach with a manually designed evaluation function. It does not use a neural network or a pretrained chess model.

## 2. Approach Summary

The bot follows these steps whenever it receives a position:

1. Read the FEN string and create a chessboard.
2. Generate all legal moves for the current player.
3. Try possible moves and explore the opponent's responses.
4. Evaluate the positions reached after searching several moves ahead.
5. Prefer moves that improve material and piece positions.
6. Avoid exploring unnecessary branches using alpha-beta pruning.
7. Continue searching deeper while time is available.
8. Return the best move found in the available time.

The bot uses the `python-chess` library to handle chess rules and legal moves. The search and move-selection logic are implemented in `bot.py`.

## 3. How the Bot Thinks

### 3.1 Looking Ahead – Negamax

Let the bot has three possible moves. It needs to decide which one gives it the best future position.

It cannot simply look at the immediate result of a move. It must also consider how the opponent can respond.

The bot uses Negamax, a simplified form of minimax search.

The main mathematical idea is:

\[
Score(\text{our move}) =
-Score(\text{opponent's best response})
\]

More generally:

\[
N(s,d)=\max_{m\in Legal(s)}
[-N(s_m,d-1)]
\]

Here:

- \(s\) represents the current chess position.
- \(d\) is the remaining search depth.
- \(m\) is a legal move.
- \(s_m\) is the position after making that move.

The negative sign is important because a good position for the opponent is a bad position for us.

The bot repeats this process until it reaches its search depth or runs out of time.

### 3.2 Reducing Unnecessary Work – Alpha-Beta Pruning

Searching every possible move can become extremely expensive.

For example, if a position has around 30 legal moves, looking ahead four plies could involve roughly:

\[
30^4=810,000
\]

possible move sequences in a simplified example.

Alpha-beta pruning reduces this work.

It maintains two values:

- Alpha: the best score the current player can already guarantee.
- Beta: the score beyond which the opponent would choose another option.

When the search discovers that a branch cannot improve the current decision, it stops exploring that branch.

The mathematical cutoff condition is:

\[
\alpha \geq \beta
\]

This allows the bot to examine fewer positions while preserving the result of the underlying minimax search, assuming the same search tree and evaluation.

### 3.3 Searching Deeper – Iterative Deepening

The tournament has a one-second limit for each move. Therefore, the bot cannot search indefinitely.

It uses iterative deepening.

Instead of immediately attempting a very deep search, it searches:

- Depth 1
- Depth 2
- Depth 3
- Depth 4
- And so on.

After completing each depth, it saves the best move found.

If the time limit is reached during a deeper search, it returns the move from the last completed depth.

The internal search budget is set to 0.66 seconds to leave some time for additional processing and runtime overhead.

This makes the bot more reliable under a strict time limit.

### 3.4 Avoiding Unstable Positions – Quiescence Search

Sometimes a search reaches its depth limit immediately after a capture.

For example, the bot may capture an opponent's rook, but the opponent can immediately recapture the attacking piece.

Evaluating the position before that response could produce a misleading result.

Quiescence search addresses this problem by continuing to examine tactical moves, especially captures and promotions.

If the king is in check, the bot searches all legal evasions instead of assuming that the current position can be evaluated without moving.

This helps the bot avoid stopping its evaluation in the middle of an important tactical sequence.

### 3.5 Remembering Previous Calculations – Transposition Table

Different move sequences can sometimes lead to the same chess position.

Calculating that position again wastes time.

The bot uses a dictionary called a transposition table to store information about positions it has already searched.

It stores:

- The search depth.
- The calculated score.
- Whether the score is exact or a bound.
- The best move found.

When the same position appears again during the search, the bot can reuse the stored information.

The table is cleared at the beginning of each new move.

## 4. How the Bot Evaluates a Chess Position

Searching moves is only half of the problem. The bot also needs to decide whether a position is good or bad.

For this, it uses a handcrafted evaluation function.

The evaluation is calculated from White's perspective:

- Positive score means White is better.
- Negative score means Black is better.
- Zero means the position is approximately equal according to the evaluation function.

The main evaluation components are:

### 4.1 Material Value

Every piece receives a numerical value.

| Piece | Value |
|---|---:|
| Pawn | 100 |
| Knight | 320 |
| Bishop | 335 |
| Rook | 500 |
| Queen | 900 |
| King | 0 |

For example, if one side has an extra bishop, the material difference is approximately 335 points.

These values are relative weights used by the evaluation function, not probabilities of winning.

### 4.2 Piece-Square Tables

Having a piece is important, but where that piece is placed also matters.

The bot uses a piece-square table containing 64 values for each piece type.

These values give bonuses or penalties depending on the square occupied by a piece.

For example:

- Knights are encouraged to occupy central squares.
- Pawns receive bonuses for advancing.
- Bishops receive positional bonuses for useful squares.
- Rooks and queens receive their own positional preferences.
- The king's table encourages safer positions during the earlier stages of the game.

The calculation is:

\[
Piece\ Score =
Material\ Value + Square\ Bonus
\]

Black's piece-square table is mirrored so that both colours receive equivalent positional treatment.

### 4.3 Bishop Pair Bonus

Having two bishops can be useful because they control squares of both colours.

The bot therefore adds:

\[
+30
\]

to White's evaluation when White has at least two bishops, and subtracts 30 when Black has at least two bishops.

### 4.4 Castling Rights

The bot also considers whether either player still has castling rights.

When enough pieces remain on the board, it gives 12 points for each available castling option, relative to the opponent.

This is a small positional bonus intended to reward the possibility of improving king safety.

### 4.5 Final Evaluation

The position score combines the different components:

\[
Evaluation =
Material + Position + Bishop\ Pair + Castling
\]

The result is then converted into the perspective of the player whose turn it is.

This score helps the search algorithm compare different possible moves.

## 5. Time Management and Reliability

The bot uses a time limit of 0.66 seconds for its internal search.

It checks the clock periodically rather than at every node, reducing the overhead of frequent time checks.

A legal fallback move is selected before searching begins.

Therefore, if the search cannot complete another depth, the bot still has a previously available legal move.

The final public function also checks that the returned UCI move is legal before returning it.

## 6. Training Data and Sources

This project does not use machine learning or model training.

Therefore:

- No training dataset is used.
- No external chess-game dataset is used.
- No pretrained model is used.
- No neural-network weights are required.
- No training or fine-tuning is performed.

The piece values, piece-square tables, and evaluation bonuses are manually defined numerical parameters.

They are used directly by the evaluation function and are not learned from training examples.

## 7. External Libraries and References

### python-chess

The project uses `python-chess` for:

- Reading FEN positions.
- Representing the chessboard.
- Generating legal moves.
- Applying and undoing moves.
- Checking captures, checkmate, and stalemate.
- Converting moves into UCI notation.

Documentation:

https://python-chess.readthedocs.io/

### Algorithmic References

The search approach is based on established classical chess-programming concepts:

1. **Minimax and Negamax:** Used to explore possible moves and opponent responses.
2. **Alpha-Beta Pruning:** Used to skip branches that cannot improve the decision.
3. **Iterative Deepening:** Used to search progressively deeper under a time limit.
4. **Quiescence Search:** Used to extend tactical positions beyond the normal search depth.
5. **Transposition Tables:** Used to reuse previously calculated search information.
6. **Piece-Square Tables:** Used to introduce positional knowledge into the evaluation function.

These are algorithmic concepts used in the implementation, not external chess engines incorporated into the bot.

### External Chess Engines

The submitted bot does not call Stockfish, Leela Chess Zero, or any other chess engine to select moves.

It does not depend on opening books or tablebases.

The strategic move selection is performed by the search and evaluation code in `bot.py`.

## 8. Testing and Results

The bot was tested on different types of positions:

- Opening positions.
- Middlegame positions.
- Endgame positions.
- Castling positions.
- En passant positions.
- Pawn promotion positions.
- Randomly generated positions.

It was also tested against four local baseline opponents.

| Opponent | Wins | Draws | Losses |
|---|---:|---:|---:|
| Random Bot | 2 | 0 | 0 |
| Greedy Bot | 2 | 0 | 0 |
| Minimax-2 | 1 | 1 | 0 |
| Minimax-3 | 1 | 1 | 0 |
| **Total** | **6** | **2** | **0** |

These results come from local testing and do not represent official tournament performance.

## 9. Code Development and Provenance

The bot's search, evaluation, time-management, and move-selection logic were developed specifically for this project through implementation, testing, debugging, and AI-assisted development.

The `python-chess` library is an external dependency used for chess rules and board operations.

The library does not make the strategic decisions for the bot.

No external chess-engine code, pretrained model, opening book, or tablebase is incorporated into the submitted implementation.

## 10. Submission Interface

The evaluation environment calls:

```python
def get_move(fen: str) -> str:
```

Input: A standard-chess position in FEN format.

Output: Exactly one legal move in UCI format.

Examples:
- `e2e4` – Normal move.
- `e7e8q` – Pawn promotion to queen.
- `e1g1` – Kingside castling.

The bot is designed to operate independently using CPU resources, without requiring an external chess engine or network access.
:::