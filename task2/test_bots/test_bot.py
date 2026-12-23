
import chess
import random
import time

from bot import get_move

random.seed(2026)

POSITIONS = {
    "Opening": chess.STARTING_FEN,

    "Middlegame":
        "r3k2r/ppp2ppp/2n1bn2/3qp3/3P4/2P1PN2/PP3PPP/RNBQKB1R w KQkq - 0 8",

    "Endgame":
        "8/5pk1/6p1/3p4/3P4/5KP1/8/8 w - - 0 1",

    "Castling":
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",

    "En passant":
        "4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1",

    "Promotion":
        "4k3/P7/8/8/8/8/8/4K3 w - - 0 1",
}


def generate_random_positions(count=4):
    board = chess.Board()
    positions = []

    for ply in range(45):
        if board.is_game_over():
            break

        if ply in (8, 16, 24, 32):
            positions.append(
                (f"Random position {len(positions) + 1}", board.fen())
            )

        board.push(random.choice(list(board.legal_moves)))

    return positions[:count]


def test_position(name, fen):
    board = chess.Board(fen)

    if not board.is_valid():
        raise AssertionError(f"{name}: Invalid test position")

    start = time.perf_counter()
    move_uci = get_move(fen)
    elapsed = time.perf_counter() - start

    move = chess.Move.from_uci(move_uci)

    assert move in board.legal_moves, (
        f"{name}: Illegal move returned: {move_uci}"
    )

    assert elapsed < 1.0, (
        f"{name}: Time limit exceeded: {elapsed:.3f}s"
    )

    print(
        f"{name:20} | "
        f"{move_uci:8} | "
        f"Legal: YES | "
        f"Time: {elapsed:.3f}s"
    )


def main():
    print("=" * 75)
    print("CHESS BOT STRESS TEST")
    print("=" * 75)

    tests = list(POSITIONS.items())
    tests.extend(generate_random_positions())

    for name, fen in tests:
        test_position(name, fen)

    print("\n" + "=" * 75)
    print(f"ALL {len(tests)} TESTS PASSED")
    print("=" * 75)


if __name__ == "__main__":
    main()
