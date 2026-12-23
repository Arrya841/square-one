
import chess
import random
import time

from bot import get_move

SEED = 2028
GAMES = 2
MAX_PLIES = 100
SEARCH_DEPTH = 2

random.seed(SEED)

VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 335,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

MATE = 100000


def evaluate(board, root_color):
    if board.is_checkmate():
        return -MATE if board.turn == root_color else MATE

    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    score = 0

    for piece_type, value in VALUES.items():
        score += value * len(board.pieces(piece_type, root_color))
        score -= value * len(board.pieces(piece_type, not root_color))

    return score


def minimax(board, depth, alpha, beta, root_color):
    if board.is_game_over() or depth == 0:
        return evaluate(board, root_color)

    maximizing = board.turn == root_color

    if maximizing:
        best = -float("inf")

        for move in board.legal_moves:
            board.push(move)
            score = minimax(
                board, depth - 1, alpha, beta, root_color
            )
            board.pop()

            best = max(best, score)
            alpha = max(alpha, best)

            if alpha >= beta:
                break

        return best

    else:
        best = float("inf")

        for move in board.legal_moves:
            board.push(move)
            score = minimax(
                board, depth - 1, alpha, beta, root_color
            )
            board.pop()

            best = min(best, score)
            beta = min(beta, best)

            if alpha >= beta:
                break

        return best


def minimax_move(board):
    root_color = board.turn
    best_score = -float("inf")
    best_moves = []

    for move in list(board.legal_moves):
        board.push(move)

        score = minimax(
            board,
            SEARCH_DEPTH - 1,
            -float("inf"),
            float("inf"),
            root_color
        )

        board.pop()

        if score > best_score:
            best_score = score
            best_moves = [move]
        elif score == best_score:
            best_moves.append(move)

    return random.choice(best_moves)


def play_game(bot_color, game_number):
    board = chess.Board()

    print(f"\n{'=' * 55}")
    print(f"GAME {game_number}")
    print(f"Your bot: {'White' if bot_color else 'Black'}")
    print("=" * 55)

    bot_moves = 0
    opponent_moves = 0
    start = time.perf_counter()

    while not board.is_game_over() and board.ply() < MAX_PLIES:

        if board.turn == bot_color:
            move = chess.Move.from_uci(get_move(board.fen()))

            if move not in board.legal_moves:
                print("ILLEGAL MOVE:", move)
                return "loss"

            bot_moves += 1

        else:
            move = minimax_move(board)
            opponent_moves += 1

        board.push(move)

    elapsed = time.perf_counter() - start

    print("\nFinal position:")
    print(board)
    print("\nMoves played:", board.ply())
    print("Your bot moves:", bot_moves)
    print("Minimax-2 moves:", opponent_moves)
    print(f"Elapsed: {elapsed:.1f}s")

    if board.is_checkmate():
        winner = not board.turn
        result = "win" if winner == bot_color else "loss"
    elif board.is_game_over():
        result = "draw"
    else:
        result = "draw"

    print("Result:", result.upper())
    return result


def main():
    results = {"win": 0, "draw": 0, "loss": 0}

    print("=" * 55)
    print("YOUR CHESS BOT VS MINIMAX-2")
    print("=" * 55)

    for game in range(GAMES):
        bot_color = chess.WHITE if game % 2 == 0 else chess.BLACK
        result = play_game(bot_color, game + 1)
        results[result] += 1

    print("\n" + "=" * 55)
    print("FINAL RESULTS")
    print("=" * 55)

    for result, count in results.items():
        print(f"{result.capitalize()}: {count}")

    score = results["win"] + 0.5 * results["draw"]
    print(f"Score: {score}/{GAMES}")


if __name__ == "__main__":
    main()
