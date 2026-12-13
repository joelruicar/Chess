from dataclasses import dataclass
from typing import Any

from square import Square


@dataclass(frozen=True)
class ParsedMove:
    initial: Square
    final: Square


def parse_move_message(message: Any) -> ParsedMove:
    if not isinstance(message, dict) or message.get("type") != "move":
        raise ValueError("El mensaje debe ser un movimiento.")

    initial_data = message.get("initial")
    final_data = message.get("final")
    if not isinstance(initial_data, dict) or not isinstance(final_data, dict):
        raise ValueError("Movimiento con formato inválido.")

    try:
        initial = Square(int(initial_data["row"]), int(initial_data["col"]))
        final = Square(int(final_data["row"]), int(final_data["col"]))
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("Movimiento con formato inválido.") from error

    if not Square.in_range(initial.row, initial.col, final.row, final.col):
        raise ValueError("Casillas fuera del tablero.")
    return ParsedMove(initial, final)
