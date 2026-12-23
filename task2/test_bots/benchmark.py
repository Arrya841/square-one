
import chess
import time

from bot import _bot, get_move


POSITIONS = {
    "Opening": chess.STARTING_FEN,

    "Middlegame":
        "r3k2r/ppp2ppp/2n1bn2/3qp3/3P4/2P1PN2/PP3PPP/RNBQKB1R w KQkq - 0 8",

    "Endgame":
        "8/5pk1/6p1/3p4/3P4/5KP1/8/8 w - - 0 1",
}


print("=" * 65)
print("CHESS BOT BENCHMARK")
print("=" * 65)

times = []

for name, fen in POSITIONS.items():

    board = chess.Board(fen)

    start = time.perf_counter()

    move = get_move(fen)

    elapsed = time.perf_counter() - start

    legal = move in [m.uci() for m in board.legal_moves]

    times.append(elapsed)

    print("\n" + "-" * 50)
    print(name)
    print("-" * 50)

    print("Move:", move)
    print("Legal:", legal)
    print(f"Time: {elapsed:.3f}s")
    print("Completed depth:", _bot.completed_depth)
    print("Nodes:", _bot.nodes)

    assert legal, "Illegal move returned!"
    assert _bot.nodes > 0, "Search did not run!"
    assert _bot.completed_depth >= 1, "No completed search depth!"

    assert elapsed < 1.0, "Exceeded one-second limit!"


print("\n" + "=" * 65)
print("SUMMARY")
print("=" * 65)

print(f"Average time: {sum(times) / len(times):.3f}s")
print(f"Maximum time: {max(times):.3f}s")

print("\nALL TESTS PASSED")
