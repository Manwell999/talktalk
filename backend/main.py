import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from socketio import ASGIApp
from socket_server import sio
from broadcast import start_broadcast, BROADCAST_ROOM
from private_rooms import manager as room_manager, _run_room, _room_tasks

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

@sio.on("create_room")
async def create_room(sid, data):
    code = room_manager.create_room()
    await sio.enter_room(sid, code)
    task = asyncio.create_task(_run_room(code))
    _room_tasks[code] = task
    await sio.emit("room_created", {"code": code}, to=sid)

@sio.on("join_room")
async def join_room(sid, data):
    code = data.get("code", "").upper()
    room = room_manager.get_room(code)
    if not room:
        await sio.emit("room_error", {"message": "Room not found"}, to=sid)
        return
    await sio.enter_room(sid, code)
    await sio.emit("joined", {"room": code}, to=sid)

@sio.on("leave_room")
async def leave_room(sid, data):
    code = data.get("code", "")
    await sio.leave_room(sid, code)

@sio.on("viewer_message")
async def viewer_message(sid, data):
    code = data.get("code", "").upper()
    message = data.get("message", "").strip()
    if message and room_manager.get_room(code):
        room_manager.queue_viewer_message(code, message)

VIEWER_CHAT_ROOM = "viewer_chat"

@sio.on("viewer_chat")
async def viewer_chat(sid, data):
    name = data.get("name", "Anonymous").strip()[:20]
    message = data.get("message", "").strip()[:200]
    if not message:
        return
    await sio.emit(
        "viewer_chat_message",
        {"name": name, "message": message},
        room=VIEWER_CHAT_ROOM,
    )

@sio.on("join_viewer_chat")
async def join_viewer_chat(sid, data):
    await sio.enter_room(sid, VIEWER_CHAT_ROOM)

app = ASGIApp(sio, other_asgi_app=fastapi_app)
