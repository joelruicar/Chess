import unittest

from protocol import parse_move_message


class ProtocolTests(unittest.TestCase):
    def test_parses_valid_move(self):
        parsed = parse_move_message({
            "type": "move",
            "initial": {"row": 6, "col": 4},
            "final": {"row": 4, "col": 4},
        })

        self.assertEqual((parsed.initial.row, parsed.initial.col), (6, 4))
        self.assertEqual((parsed.final.row, parsed.final.col), (4, 4))

    def test_rejects_out_of_range_move(self):
        with self.assertRaisesRegex(ValueError, "fuera del tablero"):
            parse_move_message({
                "type": "move",
                "initial": {"row": -1, "col": 0},
                "final": {"row": 0, "col": 0},
            })

    def test_rejects_non_move_message(self):
        with self.assertRaisesRegex(ValueError, "debe ser un movimiento"):
            parse_move_message({"type": "ping"})

    def test_rejects_non_mapping_move(self):
        with self.assertRaisesRegex(ValueError, "debe ser un movimiento"):
            parse_move_message([])


if __name__ == "__main__":
    unittest.main()
