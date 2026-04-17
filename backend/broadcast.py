import asyncio
from socket_server import sio
from ollama_client import OllamaClient
from agents.definitions import AGENTS
from agents.loop import AgentLoop
from history import ConversationHistory
from config import OLLAMA_HOST, OLLAMA_MODEL

BROADCAST_ROOM = "public_broadcast"

client = OllamaClient(host=OLLAMA_HOST, model=OLLAMA_MODEL)
history = ConversationHistory()
loop = AgentLoop(client, AGENTS, history)
stop_event = asyncio.Event()

def on_token(agent_name: str, token: str):
    asyncio.create_task(
        sio.emit("agent_token", {"agent": agent_name, "token": token, "room": BROADCAST_ROOM}, room=BROADCAST_ROOM)
    )

def on_start(agent_name: str):
    asyncio.create_task(
        sio.emit("agent_start", {"agent": agent_name, "room": BROADCAST_ROOM}, room=BROADCAST_ROOM)
    )

def on_done(agent_name: str):
    asyncio.create_task(
        sio.emit("agent_done", {"agent": agent_name, "room": BROADCAST_ROOM}, room=BROADCAST_ROOM)
    )

async def start_broadcast():
    await loop.run_forever(
        on_token=on_token,
        on_start=on_start,
        on_done=on_done,
        stop_event=stop_event,
    )
