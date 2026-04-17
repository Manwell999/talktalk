from fastapi import FastAPI
from socketio import ASGIApp
from socket_server import sio

fastapi_app = FastAPI(title="TalkTalk")

@fastapi_app.get("/health")
async def health():
    return {"status": "ok"}

# Mount socket.io on top of FastAPI
app = ASGIApp(sio, other_asgi_app=fastapi_app)
