import asyncio
from dataclasses import dataclass, field

from board import Board
from move import Move
from protocol import parse_move_message


@dataclass
class GameRoom:
    board: Board = field(default_factory=Board)
    clients: dict = field(default_factory=dict)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    moves_played: int = 0
    move_history: list = field(default_factory=list)

    def assign_color(self):
        if len(self.clients) >= 2:
            raise ValueError("La sala ya tiene dos jugadores.")
        return "white" if "white" not in self.clients.values() else "black"

    def add_client(self, websocket):
        color = self.assign_color()
        self.clients[websocket] = color
        return color

    def remove_client(self, websocket):
        self.clients.pop(websocket, None)

    def has_clients(self):
        return bool(self.clients)

    async def apply_move(self, websocket, message):
        async with self.lock:
            color = self.clients.get(websocket)
            parsed_move = parse_move_message(message)
            initial = parsed_move.initial
            final = parsed_move.final
            piece = self.board.squares[initial.row][initial.col].piece
            expected_color = "white" if self.moves_played % 2 == 0 else "black"
            if color != expected_color or piece is None or piece.color != color:
                raise ValueError("No es tu turno.")

            self.board.calc_moves(piece, initial.row, initial.col)
            move = Move(initial, final)
            if not self.board.valid_move(piece, move):
                raise ValueError("Movimiento ilegal.")

            captured = self.board.squares[final.row][final.col].has_piece()
            self.board.move(piece, move)
            self.moves_played += 1
            move_message = {
                "type": "move",
                "initial": {"row": initial.row, "col": initial.col},
                "final": {"row": final.row, "col": final.col},
                "captured": captured,
            }
            self.move_history.append(move_message)
            return move_message
