import unittest

from board import Board
from move import Move
from piece import King, Pawn
from square import Square


class BoardTests(unittest.TestCase):
    def setUp(self):
        self.board = Board()

    def test_initial_position(self):
        self.assertIsInstance(self.board.squares[7][4].piece, King)
        self.assertIsInstance(self.board.squares[0][4].piece, King)
        self.assertIsInstance(self.board.squares[6][4].piece, Pawn)

    def test_white_pawn_can_move_two_squares(self):
        pawn = self.board.squares[6][4].piece
        self.board.calc_moves(pawn, 6, 4)

        self.assertIn(Move(Square(6, 4), Square(4, 4)), pawn.moves)

    def test_move_updates_board(self):
        pawn = self.board.squares[6][4].piece
        move = Move(Square(6, 4), Square(4, 4))
        self.board.calc_moves(pawn, 6, 4)

        self.assertTrue(self.board.valid_move(pawn, move))
        self.board.move(pawn, move)

        self.assertIsNone(self.board.squares[6][4].piece)
        self.assertIs(self.board.squares[4][4].piece, pawn)
