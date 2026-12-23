
import chess
import random
import time

from bot import get_move


# ============================================================
# CONFIGURATION
# ============================================================

GAMES = 2
MAX_PLIES = 100
SEARCH_DEPTH = 3

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

MATE_SCORE = 100000

random.seed(42)


# ============================================================
# EVALUATION
# ============================================================

def evaluate(board, perspective):
    if board.is_checkmate():
        return -MATE_SCORE if board.turn == perspective else MATE_SCORE

    if (
        board.is_stalemate()
        or board.is_insufficient_material()
        or board.can_claim_draw()
    ):
        return 0

    score = 0

    for piece_type, value in PIECE_VALUES.items():
        score += len(board.pieces(piece_type, perspective)) * value
        score -= len(board.pieces(piece_type, not perspective)) * value

    return score


# ============================================================
# MINIMAX WITH ALPHA-BETA PRUNING
# ============================================================

def minimax(board, depth, alpha, beta, perspective):

    if depth == 0 or board.is_game_over(claim_draw=True):
        return evaluate(board, perspective)

    maximizing = board.turn == perspective

    moves = list(board.legal_moves)
    random.shuffle(moves)

    if maximizing:
        best_score = -float("inf")

        for move in moves:
            board.push(move)
            score = minimax(
                board, depth - 1, alpha, beta, perspective
            )
            board.pop()

            best_score = max(best_score, score)
            alpha = max(alpha, best_score)

            if beta <= alpha:
                break

        return best_score

    else:
        best_score = float("inf")

        for move in moves:
            board.push(move)
            score = minimax(
                board, depth - 1, alpha, beta, perspective
            )
            board.pop()

            best_score = min(best_score, score)
            beta = min(beta, best_score)

            if beta <= alpha:
                break

        return best_score


# ============================================================
# MINIMAX-3 MOVE SELECTION
# ============================================================

def minimax3_move(board):

    legal_moves = list(board.legal_moves)

    if not legal_moves:
        return None

    random.shuffle(legal_moves)

    best_move = legal_moves[0]
    best_score = -float("inf")
    alpha = -float("inf")
    beta = float("inf")

    perspective = board.turn

    for move in legal_moves:
        board.push(move)

        score = minimax(
            board,
            SEARCH_DEPTH - 1,
            alpha,
            beta,
            perspective,
        )

        board.pop()

        if score > best_score:
            best_score = score
            best_move = move

        alpha = max(alpha, best_score)

    return best_move


# ============================================================
# PLAY ONE GAME
# ============================================================

def play_game(game_number, bot_color):

    board = chess.Board()
    bot_moves = 0
    opponent_moves = 0

    start_time = time.perf_counter()

    print("\n" + "=" * 55)
    print(f"GAME {game_number}")
    print(f"Your bot: {'White' if bot_color else 'Black'}")
    print("=" * 55)

    for ply in range(MAX_PLIES):

        if board.is_game_over(claim_draw=True):
            break

        if board.turn == bot_color:

            try:
                move_uci = get_move(board.fen())
                move = chess.Move.from_uci(move_uci)

                if move not in board.legal_moves:
                    print("ERROR: Your bot returned an illegal move.")
                    return "LOSS"

                board.push(move)
                bot_moves += 1

            except Exception as error:
                print("ERROR in your bot:", error)
                return "LOSS"

        else:
            move = minimax3_move(board)

            if move is None:
                break

            board.push(move)
            opponent_moves += 1

    elapsed = time.perf_counter() - start_time

    print("\nFinal position:")
    print(board)

    print("\nMoves played:", board.ply())
    print("Your bot moves:", bot_moves)
    print("Minimax-3 moves:", opponent_moves)
    print(f"Elapsed: {elapsed:.1f}s")

    if board.is_checkmate():
        winner = not board.turn

        if winner == bot_color:
            result = "WIN"
        else:
            result = "LOSS"

    elif board.is_game_over(claim_draw=True):
        result = "DRAW"

    else:
        print("Game reached the ply limit.")
        result = "DRAW"

    print("Result:", result)
    return result


# ============================================================
# MAIN TOURNAMENT
# ============================================================

def main():

    results = {
        "WIN": 0,
        "DRAW": 0,
        "LOSS": 0,
    }

    print("=" * 55)
    print("YOUR CHESS BOT VS MINIMAX-3")
    print("=" * 55)

    for game in range(1, GAMES + 1):

        # Alternate colours
        bot_color = chess.WHITE if game % 2 == 1 else chess.BLACK

        result = play_game(game, bot_color)
        results[result] += 1

    score = results["WIN"] + 0.5 * results["DRAW"]

    print("\n" + "=" * 55)
    print("FINAL RESULTS")
    print("=" * 55)

    print("Win:", results["WIN"])
    print("Draw:", results["DRAW"])
    print("Loss:", results["LOSS"])
    print(f"Score: {score}/{GAMES}")

    print("\nPrevious results:")
    print("Random:   2 wins, 0 draws, 0 losses")
    print("Greedy:   2 wins, 0 draws, 0 losses")
    print("Minimax-2: 0 wins, 2 draws, 0 losses")


if __name__ == "__main__":
    main()
