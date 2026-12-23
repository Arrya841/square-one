import time
import chess


# ============================================================
# CONFIGURATION
# ============================================================

# The tournament limit is 1 second per move. Keep a safety margin
# for slower machines and runtime overhead.
TIME_LIMIT = 0.66
MAX_DEPTH = 20
MAX_QPLY = 12
TIME_CHECK_INTERVAL = 32

MATE_SCORE = 100000
INF = 1000000

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 335,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

PST = {
    chess.PAWN: [
         0,  0,  0,  0,  0,  0,  0,  0,
        50, 50, 50, 50, 50, 50, 50, 50,
        10, 10, 20, 30, 30, 20, 10, 10,
         5,  5, 10, 25, 25, 10,  5,  5,
         0,  0,  0, 20, 20,  0,  0,  0,
         5, -5,-10,  0,  0,-10, -5,  5,
         5, 10, 10,-20,-20, 10, 10,  5,
         0,  0,  0,  0,  0,  0,  0,  0,
    ],
    chess.KNIGHT: [
        -50,-40,-30,-30,-30,-30,-40,-50,
        -40,-20,  0,  5,  5,  0,-20,-40,
        -30,  5, 10, 15, 15, 10,  5,-30,
        -30,  0, 15, 20, 20, 15,  0,-30,
        -30,  5, 15, 20, 20, 15,  5,-30,
        -30,  0, 10, 15, 15, 10,  0,-30,
        -40,-20,  0,  0,  0,  0,-20,-40,
        -50,-40,-30,-30,-30,-30,-40,-50,
    ],
    chess.BISHOP: [
        -20,-10,-10,-10,-10,-10,-10,-20,
        -10,  5,  0,  0,  0,  0,  5,-10,
        -10, 10, 10, 10, 10, 10, 10,-10,
        -10,  0, 10, 10, 10, 10,  0,-10,
        -10,  5,  5, 10, 10,  5,  5,-10,
        -10,  0,  5, 10, 10,  5,  0,-10,
        -10,  0,  0,  0,  0,  0,  0,-10,
        -20,-10,-10,-10,-10,-10,-10,-20,
    ],
    chess.ROOK: [
         0,  0,  5, 10, 10,  5,  0,  0,
         5, 10, 10, 10, 10, 10, 10,  5,
        -5,  0,  0,  0,  0,  0,  0, -5,
        -5,  0,  0,  0,  0,  0,  0, -5,
        -5,  0,  0,  0,  0,  0,  0, -5,
        -5,  0,  0,  0,  0,  0,  0, -5,
        -5,  0,  0,  0,  0,  0,  0, -5,
         0,  0,  0,  5,  5,  0,  0,  0,
    ],
    chess.QUEEN: [
        -20,-10,-10, -5, -5,-10,-10,-20,
        -10,  0,  5,  0,  0,  0,  0,-10,
        -10,  5,  5,  5,  5,  5,  0,-10,
          0,  0,  5,  5,  5,  5,  0, -5,
         -5,  0,  5,  5,  5,  5,  0, -5,
        -10,  0,  5,  5,  5,  5,  0,-10,
        -10,  0,  5,  0,  0,  0,  0,-10,
        -20,-10,-10, -5, -5,-10,-10,-20,
    ],
    chess.KING: [
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -20,-30,-30,-40,-40,-30,-30,-20,
        -10,-20,-20,-20,-20,-20,-20,-10,
         20, 20,  0,  0,  0,  0, 20, 20,
         20, 30, 10,  0,  0, 10, 30, 20,
    ],
}


class SearchTimeout(Exception):
    """Raised when the search reaches its move-time budget."""


class ChessBot:
    def __init__(self):
        self.deadline = 0.0
        self.nodes = 0
        self.completed_depth = 0
        self.tt = {}

    # --------------------------------------------------------
    # TIME MANAGEMENT
    # --------------------------------------------------------

    def time_check(self):
        if time.perf_counter() >= self.deadline:
            raise SearchTimeout

    def visit_node(self):
        self.nodes += 1
        if self.nodes % TIME_CHECK_INTERVAL == 0:
            self.time_check()

    # --------------------------------------------------------
    # POSITION EVALUATION
    # Positive score means White is better.
    # --------------------------------------------------------

    def evaluate_white(self, board):
        score = 0

        for color in (chess.WHITE, chess.BLACK):
            sign = 1 if color == chess.WHITE else -1

            for piece_type in range(chess.PAWN, chess.KING + 1):
                value = PIECE_VALUES[piece_type]

                for square in board.pieces(piece_type, color):
                    index = (
                        chess.square_mirror(square)
                        if color == chess.BLACK
                        else square
                    )
                    score += sign * (value + PST[piece_type][index])

        # Bishop pair.
        if len(board.pieces(chess.BISHOP, chess.WHITE)) >= 2:
            score += 30
        if len(board.pieces(chess.BISHOP, chess.BLACK)) >= 2:
            score -= 30

        # Castling rights are useful mainly before the endgame.
        phase = 0
        for color in (chess.WHITE, chess.BLACK):
            phase += len(board.pieces(chess.KNIGHT, color))
            phase += len(board.pieces(chess.BISHOP, color))
            phase += 2 * len(board.pieces(chess.ROOK, color))
            phase += 4 * len(board.pieces(chess.QUEEN, color))

        if phase > 12:
            white_rights = (
                int(board.has_kingside_castling_rights(chess.WHITE))
                + int(board.has_queenside_castling_rights(chess.WHITE))
            )
            black_rights = (
                int(board.has_kingside_castling_rights(chess.BLACK))
                + int(board.has_queenside_castling_rights(chess.BLACK))
            )
            score += 12 * (white_rights - black_rights)

        return score

    def evaluate(self, board):
        score = self.evaluate_white(board)
        return score if board.turn == chess.WHITE else -score

    # --------------------------------------------------------
    # MOVE ORDERING
    # --------------------------------------------------------

    def move_order_score(self, board, move, tt_move=None):
        if tt_move is not None and move == tt_move:
            return 1_000_000

        score = 0

        if board.is_capture(move):
            victim = board.piece_at(move.to_square)

            # En passant has no piece on the destination square.
            victim_value = (
                PIECE_VALUES[chess.PAWN]
                if victim is None
                else PIECE_VALUES[victim.piece_type]
            )

            attacker = board.piece_at(move.from_square)
            attacker_value = PIECE_VALUES[attacker.piece_type]
            score += 10_000 + 10 * victim_value - attacker_value

        if move.promotion:
            score += 8_000 + PIECE_VALUES[move.promotion]

        # A small preference for checking moves can help find forcing lines.
        # Avoid making every move-ordering pass expensive with extra analysis.
        return score

    def ordered_moves(self, board, tt_move=None, captures_only=False):
        if captures_only:
            moves = [
                move for move in board.legal_moves
                if board.is_capture(move) or move.promotion
            ]
        else:
            moves = list(board.legal_moves)

        moves.sort(
            key=lambda move: self.move_order_score(board, move, tt_move),
            reverse=True,
        )
        return moves

    # --------------------------------------------------------
    # QUIESCENCE SEARCH
    # --------------------------------------------------------

    def quiescence(self, board, alpha, beta, ply=0):
        self.visit_node()

        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_stalemate() or board.is_insufficient_material():
            return 0

        in_check = board.is_check()

        if not in_check:
            stand_pat = self.evaluate(board)

            if stand_pat >= beta:
                return beta
            if stand_pat > alpha:
                alpha = stand_pat

            if ply >= MAX_QPLY:
                return alpha

            moves = self.ordered_moves(board, captures_only=True)
        else:
            # When checked, search every legal evasion. Stand-pat is illegal.
            moves = self.ordered_moves(board)

        for move in moves:
            board.push(move)
            try:
                score = -self.quiescence(
                    board, -beta, -alpha, ply + 1
                )
            finally:
                board.pop()

            if score >= beta:
                return beta
            if score > alpha:
                alpha = score

        return alpha

    # --------------------------------------------------------
    # NEGAMAX + ALPHA-BETA + TRANSPOSITION TABLE
    # --------------------------------------------------------

    def negamax(self, board, depth, alpha, beta, ply=0):
        self.visit_node()

        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_stalemate() or board.is_insufficient_material():
            return 0

        if depth <= 0:
            return self.quiescence(board, alpha, beta, ply)

        original_alpha = alpha
        original_beta = beta

        # Search-only cache. No opening book or precomputed position table.
        key = board.fen()
        cached = self.tt.get(key)
        tt_move = None

        if cached is not None:
            cached_depth, cached_score, flag, tt_move = cached

            if cached_depth >= depth:
                if flag == 0:       # Exact
                    return cached_score
                if flag == 1:       # Lower bound
                    alpha = max(alpha, cached_score)
                elif flag == 2:     # Upper bound
                    beta = min(beta, cached_score)

                if alpha >= beta:
                    return cached_score

        moves = self.ordered_moves(board, tt_move)
        if not moves:
            return 0

        best_score = -INF
        best_move = None

        for move in moves:
            board.push(move)
            try:
                score = -self.negamax(
                    board, depth - 1, -beta, -alpha, ply + 1
                )
            finally:
                board.pop()

            if score > best_score:
                best_score = score
                best_move = move

            if score > alpha:
                alpha = score

            if alpha >= beta:
                break

        if best_score <= original_alpha:
            flag = 2
        elif best_score >= original_beta:
            flag = 1
        else:
            flag = 0

        self.tt[key] = (depth, best_score, flag, best_move)
        return best_score

    # --------------------------------------------------------
    # ROOT SEARCH
    # --------------------------------------------------------

    def search_root(self, board, depth, alpha, beta):
        tt_entry = self.tt.get(board.fen())
        tt_move = tt_entry[3] if tt_entry else None
        moves = self.ordered_moves(board, tt_move)

        if not moves:
            return None, 0

        best_move = moves[0]
        best_score = -INF

        for move in moves:
            self.time_check()

            board.push(move)
            try:
                score = -self.negamax(
                    board, depth - 1, -beta, -alpha, 1
                )
            finally:
                board.pop()

            if score > best_score:
                best_score = score
                best_move = move

            if score > alpha:
                alpha = score

            if alpha >= beta:
                break

        return best_move, best_score

    # --------------------------------------------------------
    # PUBLIC BOT ENTRY
    # --------------------------------------------------------

    def get_move(self, fen):
        board = chess.Board(fen)
        legal_moves = list(board.legal_moves)

        if not legal_moves:
            return None

        # A legal fallback is available before search begins.
        fallback_moves = self.ordered_moves(board)
        best_move = fallback_moves[0]

        self.nodes = 0
        self.completed_depth = 0
        self.tt = {}
        self.deadline = time.perf_counter() + TIME_LIMIT

        # Iterative deepening: only keep a move from a fully completed depth.
        for depth in range(1, MAX_DEPTH + 1):
            try:
                self.time_check()
                current_best, _score = self.search_root(
                    board, depth, -INF, INF
                )
                if current_best is not None:
                    best_move = current_best
                    self.completed_depth = depth
            except SearchTimeout:
                break

        return best_move.uci()


_bot = ChessBot()


def get_move(fen: str) -> str:
    """Return one legal UCI move for the supplied FEN."""
    board = chess.Board(fen)
    legal_moves = list(board.legal_moves)

    if not legal_moves:
        raise ValueError("No legal moves in this position.")

    try:
        move_uci = _bot.get_move(fen)

        if move_uci is None:
            return legal_moves[0].uci()

        move = chess.Move.from_uci(move_uci)
        if move not in board.legal_moves:
            return legal_moves[0].uci()

        return move_uci

    except SearchTimeout:
        return legal_moves[0].uci()


if __name__ == "__main__":
    # Quick local smoke test:
    # python bot.py
    test_board = chess.Board()
    print("FEN:", test_board.fen())
    print("Move:", get_move(test_board.fen()))
