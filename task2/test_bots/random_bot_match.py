
import chess
import random
import time

from bot import get_move

SEED = 2026
GAMES = 2
MAX_PLIES = 80

random.seed(SEED)


def random_move(board):
    return random.choice(list(board.legal_moves))


def play_game(bot_color, game_number):
    board = chess.Board()

    print(f"\n{'=' * 55}")
    print(f"GAME {game_number}")
    print(f"Your bot: {'White' if bot_color else 'Black'}")
    print("=" * 55)

    bot_moves = 0
    random_moves = 0
    start = time.perf_counter()

    while not board.is_game_over() and board.ply() < MAX_PLIES:

        if board.turn == bot_color:
            move_uci = get_move(board.fen())
            move = chess.Move.from_uci(move_uci)

            if move not in board.legal_moves:
                print("ILLEGAL MOVE:", move_uci)
                return "loss", bot_moves, random_moves

            bot_moves += 1

        else:
            move = random_move(board)
            random_moves += 1

        board.push(move)

    elapsed = time.perf_counter() - start

    print("\nFinal position:")
    print(board)

    print("\nMoves played:", board.ply())
    print("Bot moves:", bot_moves)
    print("Random moves:", random_moves)
    print(f"Elapsed: {elapsed:.1f}s")

    if board.is_checkmate():
        winner = not board.turn

        if winner == bot_color:
            result = "win"
        else:
            result = "loss"

    elif board.is_game_over():
        result = "draw"

    else:
        print("Game stopped at the ply limit.")
        result = "draw"

    print("Result:", result.upper())

    return result, bot_moves, random_moves


def main():
    results = {
        "win": 0,
        "draw": 0,
        "loss": 0
    }

    print("=" * 55)
    print("YOUR CHESS BOT VS RANDOM BOT")
    print("=" * 55)

    for game in range(GAMES):
        bot_color = chess.WHITE if game % 2 == 0 else chess.BLACK

        result, _, _ = play_game(bot_color, game + 1)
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
