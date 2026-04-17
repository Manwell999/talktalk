import asyncio
from socket_server import sio
from ollama_client import OllamaClient
from agents.definitions import AGENTS
from agents.loop import AgentLoop
from rooms.manager import RoomManager
from config import OLLAMA_HOST, OLLAMA_MODEL

client = OllamaClient(host=OLLAMA_HOST, model=OLLAMA_MODEL)
manager = RoomManager()
_room_tasks: dict[str, asyncio.Task] = {}

async def _run_room(room_code: str):
    room = manager.get_room(room_code)
    loop = AgentLoop(client, AGENTS, room["history"])
    stop = asyncio.Event()
    room["stop"] = stop

    def on_token(agent_name, token):
        asyncio.create_task(
            sio.emit("agent_token", {"agent": agent_name, "token": token, "room": room_code}, room=room_code)
        )

    def on_start(agent_name):
        asyncio.create_task(
            sio.emit("agent_start", {"agent": agent_name, "room": room_code}, room=room_code)
        )

    def on_done(agent_name):
        asyncio.create_task(
            sio.emit("agent_done", {"agent": agent_name, "room": room_code}, room=room_code)
        )

    await loop.run_forever(on_token=on_token, on_start=on_start, on_done=on_done, stop_event=stop)
