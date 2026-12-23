
import chess
import random
import time

from bot import get_move

SEED = 2027
GAMES = 2
MAX_PLIES = 100

random.seed(SEED)

VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 335,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}


def material_score(board, color):
    score = 0

    for piece_type, value in VALUES.items():
        score += value * len(board.pieces(piece_type, color))
        score -= value * len(board.pieces(piece_type, not color))

    return score


def greedy_move(board):
    legal_moves = list(board.legal_moves)

    if not legal_moves:
        return None

    best_score = -float("inf")
    best_moves = []

    for move in legal_moves:
        board.push(move)

        if board.is_checkmate():
            score = 100000
        elif board.is_stalemate() or board.is_insufficient_material():
            score = 0
        else:
            score = material_score(board, not board.turn)

            # Small bonus for giving check.
            if board.is_check():
                score += 35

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
    greedy_moves = 0
    start = time.perf_counter()

    while not board.is_game_over() and board.ply() < MAX_PLIES:

        if board.turn == bot_color:
            move_uci = get_move(board.fen())
            move = chess.Move.from_uci(move_uci)

            if move not in board.legal_moves:
                print("ILLEGAL MOVE:", move_uci)
                return "loss"

            bot_moves += 1

        else:
            move = greedy_move(board)
            greedy_moves += 1

        board.push(move)

    elapsed = time.perf_counter() - start

    print("\nFinal position:")
    print(board)
    print("\nMoves played:", board.ply())
    print("Your bot moves:", bot_moves)
    print("Greedy moves:", greedy_moves)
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
    print("YOUR CHESS BOT VS GREEDY BOT")
    print("=" * 55)

    for game in range(GAMES):
        bot_color = chess.WHITE if game % 2 == 0 else chess.BLACK
        result = play_game(bot_color, game + 1)
        results[result] += 1

    print("\n" + "=" * 55)
    print("FINAL RESULTS")
    print("=" * 55)

    print("Wins:", results["win"])
    print("Draws:", results["draw"])
    print("Losses:", results["loss"])

    score = results["win"] + 0.5 * results["draw"]
    print(f"Score: {score}/{GAMES}")

    print("\nTesting complete.")


if __name__ == "__main__":
    main()
