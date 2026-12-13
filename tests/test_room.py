import asyncio
import unittest

from room import GameRoom


class RoomTests(unittest.IsolatedAsyncioTestCase):
    async def test_assigns_colors_and_rejects_third_player(self):
        room = GameRoom()
        white = object()
        black = object()
        third = object()

        self.assertEqual(room.add_client(white), "white")
        self.assertEqual(room.add_client(black), "black")
        with self.assertRaisesRegex(ValueError, "dos jugadores"):
            room.add_client(third)

    async def test_valid_move_is_added_to_history(self):
        room = GameRoom()
        white = object()
        room.add_client(white)

        move = await room.apply_move(white, {
            "type": "move",
            "initial": {"row": 6, "col": 4},
            "final": {"row": 4, "col": 4},
        })

        self.assertEqual(move["final"], {"row": 4, "col": 4})
        self.assertEqual(len(room.move_history), 1)
        self.assertEqual(room.moves_played, 1)

    async def test_wrong_turn_does_not_change_board(self):
        room = GameRoom()
        white = object()
        black = object()
        room.add_client(white)
        room.add_client(black)

        with self.assertRaisesRegex(ValueError, "No es tu turno"):
            await room.apply_move(black, {
                "type": "move",
                "initial": {"row": 1, "col": 4},
                "final": {"row": 3, "col": 4},
            })

        self.assertEqual(room.moves_played, 0)
        self.assertIsNotNone(room.board.squares[1][4].piece)
