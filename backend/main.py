import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from socketio import ASGIApp
from socket_server import sio
from broadcast import start_broadcast, BROADCAST_ROOM

@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(start_broadcast())
    yield
    task.cancel()

fastapi_app = FastAPI(title="TalkTalk", lifespan=lifespan)

@fastapi_app.get("/health")
async def health():
    return {"status": "ok"}

@sio.on("join_broadcast")
async def join_broadcast(sid, data):
    await sio.enter_room(sid, BROADCAST_ROOM)
    await sio.emit("joined", {"room": BROADCAST_ROOM}, to=sid)

@sio.on("leave_broadcast")
async def leave_broadcast(sid, data):
    await sio.leave_room(sid, BROADCAST_ROOM)

app = ASGIApp(sio, other_asgi_app=fastapi_app)
