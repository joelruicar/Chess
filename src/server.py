import argparse
import asyncio
import json

from room import GameRoom
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed


rooms: dict[str, GameRoom] = {}


async def send(websocket, message):
    await websocket.send(json.dumps(message))


async def broadcast(room, message):
    payload = json.dumps(message)
    disconnected = []
    for websocket in room.clients:
        try:
            await websocket.send(payload)
        except (ConnectionClosed, OSError):
            disconnected.append(websocket)
    for websocket in disconnected:
        room.remove_client(websocket)


async def handle_join(websocket, first_message):
    if not isinstance(first_message, dict):
        await send(websocket, {"type": "error", "message": "Mensaje inicial inválido."})
        return None, None
    if first_message.get("type") != "join":
        await send(websocket, {"type": "error", "message": "El primer mensaje debe ser join."})
        return None, None

    raw_room_name = first_message.get("room")
    room_name = raw_room_name.strip() if isinstance(raw_room_name, str) else ""
    if not room_name or len(room_name) > 32:
        await send(websocket, {
            "type": "error",
            "message": "La sala debe tener entre 1 y 32 caracteres.",
        })
        return None, None

    room = rooms.setdefault(room_name, GameRoom())
    async with room.lock:
        try:
            color = room.add_client(websocket)
        except ValueError as error:
            await send(websocket, {"type": "error", "message": str(error)})
            return None, None
        await send(websocket, {
            "type": "joined",
            "color": color,
            "players": len(room.clients),
        })
        for move in room.move_history:
            await send(websocket, move)
        if len(room.clients) == 2:
            await broadcast(room, {"type": "start"})
    return room_name, room


async def handler(websocket):
    room_name = None
    room = None
    try:
        try:
            first_message = json.loads(await websocket.recv())
        except json.JSONDecodeError:
            await send(websocket, {"type": "error", "message": "JSON inicial inválido."})
            return

        room_name, room = await handle_join(websocket, first_message)
        if room is None:
            return

        async for raw_message in websocket:
            try:
                message = json.loads(raw_message)
            except json.JSONDecodeError:
                await send(websocket, {"type": "error", "message": "JSON inválido."})
                continue
            if not isinstance(message, dict) or message.get("type") != "move":
                await send(websocket, {
                    "type": "error",
                    "message": "Tipo de mensaje no soportado.",
                })
                continue
            try:
                move_message = await room.apply_move(websocket, message)
            except ValueError as error:
                await send(websocket, {"type": "error", "message": str(error)})
                continue
            await broadcast(room, move_message)
    except ConnectionClosed:
        return
    finally:
        if room is not None and room_name is not None:
            async with room.lock:
                room.remove_client(websocket)
                if not room.has_clients():
                    rooms.pop(room_name, None)


async def main(host, port):
    async with serve(handler, host, port):
        print(f"Servidor de ajedrez escuchando en ws://{host}:{port}")
        await asyncio.Future()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Servidor WebSocket para Chess")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    asyncio.run(main(args.host, args.port))
