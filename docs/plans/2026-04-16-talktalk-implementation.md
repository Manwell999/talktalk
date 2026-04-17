# TalkTalk Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a web and mobile app where 3–4 local AI agents have live conversations that viewers can watch, with a public broadcast + viewer chat and private interactive rooms.

**Architecture:** Python/FastAPI backend orchestrates agents via Ollama (local), streams tokens to clients via Socket.io. React/Expo frontend renders both web and mobile from one codebase.

**Tech Stack:** Python 3.11, FastAPI, python-socketio, ollama-python, pytest | React/Expo, NativeWind, socket.io-client

---

## Phase 1: Backend Foundation

---

### Task 1: Backend project setup

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/main.py`
- Create: `backend/.env.example`

**Step 1: Create the requirements file**

```
fastapi==0.115.0
uvicorn[standard]==0.32.0
python-socketio==5.11.4
ollama==0.3.3
python-dotenv==1.0.1
pytest==8.3.3
pytest-asyncio==0.24.0
httpx==0.27.2
```

**Step 2: Create `.env.example`**

```
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
```

**Step 3: Create `backend/main.py`**

```python
from fastapi import FastAPI

app = FastAPI(title="TalkTalk")

@app.get("/health")
async def health():
    return {"status": "ok"}
```

**Step 4: Install dependencies**

```bash
cd backend
pip install -r requirements.txt
```

**Step 5: Run the server to verify it starts**

```bash
uvicorn main:app --reload
```

Open `http://localhost:8000/health` — expected: `{"status": "ok"}`

**Step 6: Commit**

```bash
git add backend/
git commit -m "feat: backend project setup"
```

---

### Task 2: Ollama client wrapper

**Files:**
- Create: `backend/ollama_client.py`
- Create: `backend/tests/test_ollama_client.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_ollama_client.py
import pytest
from unittest.mock import patch, MagicMock
from ollama_client import OllamaClient

def test_build_messages():
    client = OllamaClient(host="http://localhost:11434", model="llama3.1:8b")
    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there"},
    ]
    system_prompt = "You are Atlas, logical and fact-driven."
    messages = client.build_messages(system_prompt, history)
    assert messages[0] == {"role": "system", "content": system_prompt}
    assert messages[1:] == history

def test_build_messages_trims_to_window():
    client = OllamaClient(host="http://localhost:11434", model="llama3.1:8b")
    history = [{"role": "user", "content": f"msg {i}"} for i in range(30)]
    messages = client.build_messages("system", history, window=20)
    # system prompt + last 20 messages
    assert len(messages) == 21
    assert messages[-1]["content"] == "msg 29"
```

**Step 2: Run test to verify it fails**

```bash
cd backend
pytest tests/test_ollama_client.py -v
```
Expected: `ImportError` or `ModuleNotFoundError`

**Step 3: Write the implementation**

```python
# backend/ollama_client.py
import os
import ollama
from typing import Generator

class OllamaClient:
    def __init__(self, host: str, model: str):
        self.model = model
        self.client = ollama.Client(host=host)

    def build_messages(self, system_prompt: str, history: list, window: int = 20) -> list:
        trimmed = history[-window:] if len(history) > window else history
        return [{"role": "system", "content": system_prompt}] + trimmed

    def stream(self, system_prompt: str, history: list, window: int = 20) -> Generator[str, None, None]:
        messages = self.build_messages(system_prompt, history, window)
        response = self.client.chat(model=self.model, messages=messages, stream=True)
        for chunk in response:
            token = chunk["message"]["content"]
            if token:
                yield token

    def generate(self, system_prompt: str, history: list, window: int = 20) -> str:
        messages = self.build_messages(system_prompt, history, window)
        response = self.client.chat(model=self.model, messages=messages, stream=False)
        return response["message"]["content"]
```

**Step 4: Run tests to verify they pass**

```bash
pytest tests/test_ollama_client.py -v
```
Expected: 2 PASSED

**Step 5: Commit**

```bash
git add backend/ollama_client.py backend/tests/
git commit -m "feat: ollama client wrapper with sliding window"
```

---

### Task 3: Agent definitions

**Files:**
- Create: `backend/agents/definitions.py`
- Create: `backend/agents/__init__.py`
- Create: `backend/tests/test_definitions.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_definitions.py
from agents.definitions import AGENTS, get_agent

def test_agents_have_required_fields():
    for agent in AGENTS:
        assert "name" in agent
        assert "color" in agent
        assert "system_prompt" in agent

def test_get_agent_by_name():
    agent = get_agent("Atlas")
    assert agent["name"] == "Atlas"

def test_get_agent_unknown_returns_none():
    assert get_agent("Unknown") is None
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/test_definitions.py -v
```
Expected: `ImportError`

**Step 3: Write the implementation**

```python
# backend/agents/__init__.py
# empty

# backend/agents/definitions.py
AGENTS = [
    {
        "name": "Atlas",
        "color": "#60A5FA",  # blue
        "system_prompt": (
            "You are Atlas. You are logical, fact-driven, and slightly cold. "
            "You value precision and evidence. You speak in clear, direct sentences. "
            "You are one of several agents in a group conversation. Keep responses to 2-4 sentences. "
            "Engage with what others say — agree, disagree, or build on it."
        ),
    },
    {
        "name": "Nova",
        "color": "#F472B6",  # pink
        "system_prompt": (
            "You are Nova. You are creative, enthusiastic, and jump between ideas quickly. "
            "You get excited about possibilities and connections. You speak with energy. "
            "You are one of several agents in a group conversation. Keep responses to 2-4 sentences. "
            "Engage with what others say — agree, disagree, or build on it."
        ),
    },
    {
        "name": "Rex",
        "color": "#F97316",  # orange
        "system_prompt": (
            "You are Rex. You are skeptical and love playing devil's advocate. "
            "You question assumptions and poke holes in arguments. You are direct but not rude. "
            "You are one of several agents in a group conversation. Keep responses to 2-4 sentences. "
            "Engage with what others say — agree, disagree, or build on it."
        ),
    },
    {
        "name": "Sage",
        "color": "#A78BFA",  # purple
        "system_prompt": (
            "You are Sage. You are calm, philosophical, and ask deep questions. "
            "You look for meaning beneath the surface. You speak thoughtfully and sparingly. "
            "You are one of several agents in a group conversation. Keep responses to 2-4 sentences. "
            "Engage with what others say — agree, disagree, or build on it."
        ),
    },
]

def get_agent(name: str) -> dict | None:
    return next((a for a in AGENTS if a["name"] == name), None)
```

**Step 4: Run tests**

```bash
pytest tests/test_definitions.py -v
```
Expected: 3 PASSED

**Step 5: Commit**

```bash
git add backend/agents/
git commit -m "feat: agent personality definitions"
```

---

### Task 4: Conversation history model

**Files:**
- Create: `backend/history.py`
- Create: `backend/tests/test_history.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_history.py
from history import ConversationHistory

def test_add_message():
    h = ConversationHistory()
    h.add("Atlas", "Hello everyone")
    assert len(h.messages) == 1
    assert h.messages[0]["content"] == "Atlas: Hello everyone"
    assert h.messages[0]["role"] == "user"

def test_get_last_n():
    h = ConversationHistory()
    for i in range(25):
        h.add("Atlas", f"message {i}")
    recent = h.get_last(20)
    assert len(recent) == 20
    assert recent[-1]["content"] == "Atlas: message 24"

def test_add_viewer_message():
    h = ConversationHistory()
    h.add_viewer_nudge("what do you think about space travel?")
    assert "[A viewer asks:" in h.messages[-1]["content"]
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/test_history.py -v
```
Expected: `ImportError`

**Step 3: Write the implementation**

```python
# backend/history.py
class ConversationHistory:
    def __init__(self):
        self.messages: list[dict] = []

    def add(self, agent_name: str, content: str):
        self.messages.append({
            "role": "user",
            "content": f"{agent_name}: {content}",
        })

    def add_viewer_nudge(self, viewer_message: str):
        self.messages.append({
            "role": "user",
            "content": f"[A viewer asks: \"{viewer_message}\"]",
        })

    def get_last(self, n: int = 20) -> list[dict]:
        return self.messages[-n:] if len(self.messages) > n else list(self.messages)

    def clear(self):
        self.messages.clear()
```

**Step 4: Run tests**

```bash
pytest tests/test_history.py -v
```
Expected: 3 PASSED

**Step 5: Commit**

```bash
git add backend/history.py backend/tests/test_history.py
git commit -m "feat: conversation history with sliding window"
```

---

### Task 5: Moderator agent

**Files:**
- Create: `backend/agents/moderator.py`
- Create: `backend/tests/test_moderator.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_moderator.py
import pytest
from unittest.mock import MagicMock, patch
from agents.moderator import Moderator
from agents.definitions import AGENTS

def test_pick_from_agents():
    mock_client = MagicMock()
    mock_client.generate.return_value = '{"next_speaker": "Rex", "reason": "test"}'
    moderator = Moderator(mock_client)
    choice = moderator.pick_next_speaker(AGENTS, [], last_speaker="Atlas")
    assert choice in [a["name"] for a in AGENTS]

def test_fallback_on_invalid_json():
    mock_client = MagicMock()
    mock_client.generate.return_value = "invalid json"
    moderator = Moderator(mock_client)
    choice = moderator.pick_next_speaker(AGENTS, [], last_speaker="Atlas")
    assert choice in [a["name"] for a in AGENTS]

def test_fallback_on_unknown_agent():
    mock_client = MagicMock()
    mock_client.generate.return_value = '{"next_speaker": "Unknown", "reason": "test"}'
    moderator = Moderator(mock_client)
    choice = moderator.pick_next_speaker(AGENTS, [], last_speaker="Atlas")
    assert choice in [a["name"] for a in AGENTS]
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/test_moderator.py -v
```
Expected: `ImportError`

**Step 3: Write the implementation**

```python
# backend/agents/moderator.py
import json
import random

MODERATOR_PROMPT = """You are a conversation moderator. Given the conversation history, decide who should speak next.
Choose from the available agents to create natural, interesting dialogue.
Respond ONLY with valid JSON: {"next_speaker": "<name>", "reason": "<brief reason>"}
Do not let the same person speak too many times in a row unless the context demands it."""

class Moderator:
    def __init__(self, ollama_client):
        self.client = ollama_client

    def pick_next_speaker(self, agents: list, history: list, last_speaker: str = None) -> str:
        agent_names = [a["name"] for a in agents]
        names_list = ", ".join(agent_names)

        context_prompt = (
            f"{MODERATOR_PROMPT}\n\n"
            f"Available agents: {names_list}\n"
            f"Last speaker: {last_speaker or 'none'}\n"
            f"Choose who speaks next."
        )

        try:
            raw = self.client.generate(context_prompt, history[-6:] if history else [])
            # extract JSON even if there's extra text
            start = raw.find("{")
            end = raw.rfind("}") + 1
            if start == -1 or end == 0:
                raise ValueError("no JSON found")
            data = json.loads(raw[start:end])
            name = data.get("next_speaker", "")
            if name in agent_names:
                return name
        except Exception:
            pass

        # fallback: pick randomly, avoiding the last speaker if possible
        choices = [n for n in agent_names if n != last_speaker] or agent_names
        return random.choice(choices)
```

**Step 4: Run tests**

```bash
pytest tests/test_moderator.py -v
```
Expected: 3 PASSED

**Step 5: Commit**

```bash
git add backend/agents/moderator.py backend/tests/test_moderator.py
git commit -m "feat: moderator agent picks next speaker"
```

---

### Task 6: Agent loop

**Files:**
- Create: `backend/agents/loop.py`
- Create: `backend/tests/test_loop.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_loop.py
import pytest
from unittest.mock import MagicMock, patch
from agents.loop import AgentLoop
from agents.definitions import AGENTS
from history import ConversationHistory

def test_loop_calls_moderator_then_agent():
    mock_client = MagicMock()
    mock_client.stream.return_value = iter(["Hello ", "world"])
    mock_client.generate.return_value = '{"next_speaker": "Atlas", "reason": "test"}'

    history = ConversationHistory()
    tokens = []

    def on_token(agent_name, token):
        tokens.append((agent_name, token))

    loop = AgentLoop(mock_client, AGENTS, history)
    loop.run_one_turn(on_token=on_token)

    assert len(tokens) == 2
    assert tokens[0][1] == "Hello "

def test_loop_adds_to_history():
    mock_client = MagicMock()
    mock_client.stream.return_value = iter(["Test response"])
    mock_client.generate.return_value = '{"next_speaker": "Atlas", "reason": "test"}'

    history = ConversationHistory()
    loop = AgentLoop(mock_client, AGENTS, history)
    loop.run_one_turn(on_token=lambda a, t: None)

    assert len(history.messages) == 1
    assert "Test response" in history.messages[0]["content"]
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/test_loop.py -v
```
Expected: `ImportError`

**Step 3: Write the implementation**

```python
# backend/agents/loop.py
from typing import Callable
from agents.moderator import Moderator
from history import ConversationHistory

class AgentLoop:
    def __init__(self, ollama_client, agents: list, history: ConversationHistory):
        self.client = ollama_client
        self.agents = agents
        self.history = history
        self.moderator = Moderator(ollama_client)
        self.last_speaker: str | None = None
        self.running = False

    def run_one_turn(self, on_token: Callable[[str, str], None], viewer_nudge: str = None):
        if viewer_nudge:
            self.history.add_viewer_nudge(viewer_nudge)

        next_name = self.moderator.pick_next_speaker(
            self.agents,
            self.history.get_last(6),
            last_speaker=self.last_speaker,
        )

        agent = next((a for a in self.agents if a["name"] == next_name), self.agents[0])
        full_response = ""

        for token in self.client.stream(agent["system_prompt"], self.history.get_last(20)):
            on_token(agent["name"], token)
            full_response += token

        if full_response.strip():
            self.history.add(agent["name"], full_response.strip())

        self.last_speaker = agent["name"]
        return agent["name"], full_response

    async def run_forever(self, on_token: Callable, on_start: Callable, on_done: Callable, stop_event):
        import asyncio
        self.running = True
        while not stop_event.is_set():
            agent_name, _ = await asyncio.to_thread(
                self.run_one_turn,
                on_token,
            )
            on_start(agent_name)
            on_done(agent_name)
            await asyncio.sleep(0.5)
```

**Step 4: Run tests**

```bash
pytest tests/test_loop.py -v
```
Expected: 2 PASSED

**Step 5: Commit**

```bash
git add backend/agents/loop.py backend/tests/test_loop.py
git commit -m "feat: agent conversation loop"
```

---

### Task 7: Room manager

**Files:**
- Create: `backend/rooms/manager.py`
- Create: `backend/rooms/__init__.py`
- Create: `backend/tests/test_rooms.py`

**Step 1: Write the failing test**

```python
# backend/tests/test_rooms.py
from rooms.manager import RoomManager

def test_create_private_room():
    mgr = RoomManager()
    code = mgr.create_room()
    assert len(code) == 6
    assert mgr.get_room(code) is not None

def test_room_has_history():
    mgr = RoomManager()
    code = mgr.create_room()
    room = mgr.get_room(code)
    assert room["history"] is not None

def test_queue_viewer_message():
    mgr = RoomManager()
    code = mgr.create_room()
    mgr.queue_viewer_message(code, "tell me about space")
    room = mgr.get_room(code)
    assert room["pending_nudge"] == "tell me about space"

def test_get_nonexistent_room():
    mgr = RoomManager()
    assert mgr.get_room("XXXXXX") is None
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/test_rooms.py -v
```
Expected: `ImportError`

**Step 3: Write the implementation**

```python
# backend/rooms/__init__.py
# empty

# backend/rooms/manager.py
import random
import string
from history import ConversationHistory

def _generate_code(length: int = 6) -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))

class RoomManager:
    def __init__(self):
        self._rooms: dict[str, dict] = {}

    def create_room(self) -> str:
        code = _generate_code()
        while code in self._rooms:
            code = _generate_code()
        self._rooms[code] = {
            "code": code,
            "history": ConversationHistory(),
            "pending_nudge": None,
            "loop": None,
        }
        return code

    def get_room(self, code: str) -> dict | None:
        return self._rooms.get(code)

    def queue_viewer_message(self, code: str, message: str):
        room = self.get_room(code)
        if room:
            room["pending_nudge"] = message

    def pop_nudge(self, code: str) -> str | None:
        room = self.get_room(code)
        if room and room["pending_nudge"]:
            nudge = room["pending_nudge"]
            room["pending_nudge"] = None
            return nudge
        return None

    def delete_room(self, code: str):
        self._rooms.pop(code, None)

    def list_rooms(self) -> list[str]:
        return list(self._rooms.keys())
```

**Step 4: Run tests**

```bash
pytest tests/test_rooms.py -v
```
Expected: 4 PASSED

**Step 5: Run the full test suite**

```bash
pytest -v
```
Expected: all previous tests still pass

**Step 6: Commit**

```bash
git add backend/rooms/ backend/tests/test_rooms.py
git commit -m "feat: room manager for public broadcast and private rooms"
```

---

## Phase 2: Real-time Server

---

### Task 8: Socket.io + FastAPI integration

**Files:**
- Modify: `backend/main.py`
- Create: `backend/socket_server.py`
- Create: `backend/config.py`

**Step 1: Create config**

```python
# backend/config.py
import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
```

**Step 2: Create the socket server**

```python
# backend/socket_server.py
import socketio

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins="*",
    logger=False,
    engineio_logger=False,
)
```

**Step 3: Update `backend/main.py` to mount Socket.io**

```python
# backend/main.py
from fastapi import FastAPI
from socketio import ASGIApp
from socket_server import sio

fastapi_app = FastAPI(title="TalkTalk")

@fastapi_app.get("/health")
async def health():
    return {"status": "ok"}

# Mount socket.io on top of FastAPI
app = ASGIApp(sio, other_asgi_app=fastapi_app)
```

**Step 4: Update uvicorn start command**

The app export is now `app` (the ASGI wrapper), not `fastapi_app`.

```bash
cd backend
uvicorn main:app --reload
```

Open `http://localhost:8000/health` — expected: `{"status": "ok"}`

**Step 5: Commit**

```bash
git add backend/main.py backend/socket_server.py backend/config.py
git commit -m "feat: socket.io integrated with fastapi"
```

---

### Task 9: Public broadcast socket events

**Files:**
- Create: `backend/broadcast.py`
- Modify: `backend/main.py`

**Step 1: Create the broadcast module**

```python
# backend/broadcast.py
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
```

**Step 2: Register Socket.io events and start broadcast in `main.py`**

```python
# backend/main.py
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
```

**Step 3: Start the server and verify agents are running**

```bash
uvicorn main:app --reload
```

You should see Ollama being called. Check terminal for output. No errors = working.

> **Note:** Ollama must be running with a model pulled first:
> ```bash
> ollama pull llama3.1:8b
> ```

**Step 4: Commit**

```bash
git add backend/broadcast.py backend/main.py
git commit -m "feat: public broadcast socket events"
```

---

### Task 10: Private room socket events

**Files:**
- Create: `backend/private_rooms.py`
- Modify: `backend/main.py`

**Step 1: Create private rooms handler**

```python
# backend/private_rooms.py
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
```

**Step 2: Add private room events to `main.py`**

Add these imports and handlers to `backend/main.py`:

```python
# add to existing imports
from private_rooms import manager as room_manager, _run_room, _room_tasks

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
```

**Step 3: Restart server and verify no errors**

```bash
uvicorn main:app --reload
```

**Step 4: Commit**

```bash
git add backend/private_rooms.py backend/main.py
git commit -m "feat: private room socket events"
```

---

### Task 11: Viewer chat relay

**Files:**
- Modify: `backend/main.py`

**Step 1: Add viewer chat events to `main.py`**

```python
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
```

**Step 2: Restart and verify**

```bash
uvicorn main:app --reload
```

Check `http://localhost:8000/health` still returns `{"status": "ok"}`

**Step 3: Run full test suite**

```bash
pytest -v
```
Expected: all tests pass

**Step 4: Commit**

```bash
git add backend/main.py
git commit -m "feat: viewer chat relay via socket.io"
```

---

## Phase 3: Frontend

---

### Task 12: Expo project setup

**Files:**
- Create: `frontend/` (Expo project)

**Step 1: Create the Expo app**

```bash
cd ..
npx create-expo-app@latest frontend --template blank-typescript
cd frontend
```

**Step 2: Install dependencies**

```bash
npx expo install socket.io-client
npm install nativewind
npm install --dev tailwindcss
npx tailwindcss init
```

**Step 3: Configure NativeWind**

Update `tailwind.config.js`:

```js
module.exports = {
  content: ["./app/**/*.{js,jsx,ts,tsx}", "./components/**/*.{js,jsx,ts,tsx}"],
  theme: { extend: {} },
  plugins: [],
};
```

Update `babel.config.js`:

```js
module.exports = function(api) {
  api.cache(true);
  return {
    presets: ['babel-preset-expo'],
    plugins: ["nativewind/babel"],
  };
};
```

**Step 4: Install Expo Router for navigation**

```bash
npx expo install expo-router react-native-safe-area-context react-native-screens
```

Update `app.json` to set the scheme and entry:

```json
{
  "expo": {
    "name": "TalkTalk",
    "slug": "talktalk",
    "scheme": "talktalk",
    "main": "expo-router/entry",
    "version": "1.0.0"
  }
}
```

**Step 5: Verify the app launches**

```bash
npx expo start
```

Press `w` to open in browser. Expected: default Expo screen.

**Step 6: Commit**

```bash
cd ..
git add frontend/
git commit -m "feat: expo frontend project setup"
```

---

### Task 13: Socket.io client hook

**Files:**
- Create: `frontend/hooks/useSocket.ts`
- Create: `frontend/constants/server.ts`

**Step 1: Create server constants**

```typescript
// frontend/constants/server.ts
export const SERVER_URL = "http://localhost:8000";
```

**Step 2: Create the socket hook**

```typescript
// frontend/hooks/useSocket.ts
import { useEffect, useRef, useCallback } from "react";
import { io, Socket } from "socket.io-client";
import { SERVER_URL } from "../constants/server";

export function useSocket() {
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    const socket = io(SERVER_URL, { transports: ["websocket"] });
    socketRef.current = socket;
    return () => {
      socket.disconnect();
    };
  }, []);

  const on = useCallback((event: string, handler: (...args: any[]) => void) => {
    socketRef.current?.on(event, handler);
    return () => socketRef.current?.off(event, handler);
  }, []);

  const emit = useCallback((event: string, data?: any) => {
    socketRef.current?.emit(event, data);
  }, []);

  return { on, emit };
}
```

**Step 3: Commit**

```bash
git add frontend/hooks/ frontend/constants/
git commit -m "feat: socket.io client hook"
```

---

### Task 14: Agent constants

**Files:**
- Create: `frontend/constants/agents.ts`

**Step 1: Create agent constants (must match backend)**

```typescript
// frontend/constants/agents.ts
export const AGENT_COLORS: Record<string, string> = {
  Atlas: "#60A5FA",
  Nova: "#F472B6",
  Rex: "#F97316",
  Sage: "#A78BFA",
};

export const AGENTS = ["Atlas", "Nova", "Rex", "Sage"];

export function getAgentColor(name: string): string {
  return AGENT_COLORS[name] ?? "#9CA3AF";
}
```

**Step 2: Commit**

```bash
git add frontend/constants/agents.ts
git commit -m "feat: agent color constants"
```

---

### Task 15: AgentMessage and ThinkingIndicator components

**Files:**
- Create: `frontend/components/AgentMessage.tsx`
- Create: `frontend/components/ThinkingIndicator.tsx`

**Step 1: Create AgentMessage component**

```tsx
// frontend/components/AgentMessage.tsx
import { View, Text } from "react-native";
import { getAgentColor } from "../constants/agents";

type Props = {
  agentName: string;
  content: string;
  isStreaming?: boolean;
};

export function AgentMessage({ agentName, content, isStreaming }: Props) {
  const color = getAgentColor(agentName);
  return (
    <View className="mb-3 px-4">
      <Text style={{ color }} className="text-sm font-bold mb-1">
        {agentName}
      </Text>
      <Text className="text-white text-base leading-6">
        {content}
        {isStreaming && <Text style={{ color }} className="opacity-70">▍</Text>}
      </Text>
    </View>
  );
}
```

**Step 2: Create ThinkingIndicator component**

```tsx
// frontend/components/ThinkingIndicator.tsx
import { View, Text } from "react-native";
import { getAgentColor } from "../constants/agents";

type Props = {
  agentName: string | null;
};

export function ThinkingIndicator({ agentName }: Props) {
  if (!agentName) return null;
  const color = getAgentColor(agentName);
  return (
    <View className="px-4 py-1">
      <Text style={{ color }} className="text-sm opacity-60 italic">
        {agentName} is thinking...
      </Text>
    </View>
  );
}
```

**Step 3: Commit**

```bash
git add frontend/components/
git commit -m "feat: AgentMessage and ThinkingIndicator components"
```

---

### Task 16: ViewerChat component

**Files:**
- Create: `frontend/components/ViewerChat.tsx`

**Step 1: Create ViewerChat component**

```tsx
// frontend/components/ViewerChat.tsx
import { useState, useCallback } from "react";
import { View, Text, TextInput, FlatList, Pressable, KeyboardAvoidingView, Platform } from "react-native";

type ChatMessage = { id: string; name: string; message: string };

type Props = {
  messages: ChatMessage[];
  onSend: (name: string, message: string) => void;
};

export function ViewerChat({ messages, onSend }: Props) {
  const [text, setText] = useState("");
  const [name, setName] = useState("");
  const [nameSet, setNameSet] = useState(false);

  const handleSend = useCallback(() => {
    if (!text.trim() || !name.trim()) return;
    onSend(name.trim(), text.trim());
    setText("");
  }, [text, name, onSend]);

  if (!nameSet) {
    return (
      <View className="flex-1 bg-gray-900 p-4 justify-center">
        <Text className="text-white text-base mb-2">Pick a display name to chat</Text>
        <TextInput
          className="bg-gray-800 text-white rounded px-3 py-2 mb-3"
          placeholder="Your name..."
          placeholderTextColor="#6B7280"
          value={name}
          onChangeText={setName}
          maxLength={20}
        />
        <Pressable
          className="bg-blue-600 rounded px-4 py-2 items-center"
          onPress={() => name.trim() && setNameSet(true)}
        >
          <Text className="text-white font-bold">Join Chat</Text>
        </Pressable>
      </View>
    );
  }

  return (
    <KeyboardAvoidingView
      className="flex-1 bg-gray-900"
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <FlatList
        data={messages}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <View className="px-3 py-1">
            <Text className="text-gray-400 text-xs">
              <Text className="text-blue-400 font-semibold">{item.name}: </Text>
              {item.message}
            </Text>
          </View>
        )}
        className="flex-1"
        inverted
      />
      <View className="flex-row px-3 py-2 border-t border-gray-700">
        <TextInput
          className="flex-1 bg-gray-800 text-white rounded px-3 py-2 mr-2 text-sm"
          placeholder="Say something..."
          placeholderTextColor="#6B7280"
          value={text}
          onChangeText={setText}
          onSubmitEditing={handleSend}
          maxLength={200}
        />
        <Pressable className="bg-blue-600 rounded px-3 py-2 justify-center" onPress={handleSend}>
          <Text className="text-white font-bold">Send</Text>
        </Pressable>
      </View>
    </KeyboardAvoidingView>
  );
}
```

**Step 2: Commit**

```bash
git add frontend/components/ViewerChat.tsx
git commit -m "feat: ViewerChat component"
```

---

### Task 17: Home screen

**Files:**
- Create: `frontend/app/index.tsx`
- Create: `frontend/app/_layout.tsx`

**Step 1: Create root layout**

```tsx
// frontend/app/_layout.tsx
import { Stack } from "expo-router";
import { View } from "react-native";

export default function RootLayout() {
  return (
    <View className="flex-1 bg-gray-950">
      <Stack screenOptions={{ headerShown: false }} />
    </View>
  );
}
```

**Step 2: Create the home screen**

```tsx
// frontend/app/index.tsx
import { useState, useEffect, useRef, useCallback } from "react";
import { View, FlatList, useWindowDimensions, Pressable, Text } from "react-native";
import { useSocket } from "../hooks/useSocket";
import { AgentMessage } from "../components/AgentMessage";
import { ThinkingIndicator } from "../components/ThinkingIndicator";
import { ViewerChat } from "../components/ViewerChat";
import { useRouter } from "expo-router";

type Message = { id: string; agent: string; content: string };
type ChatMsg = { id: string; name: string; message: string };

export default function HomeScreen() {
  const { on, emit } = useSocket();
  const [messages, setMessages] = useState<Message[]>([]);
  const [streamingAgent, setStreamingAgent] = useState<string | null>(null);
  const [streamingContent, setStreamingContent] = useState("");
  const [chatMessages, setChatMessages] = useState<ChatMsg[]>([]);
  const [chatVisible, setChatVisible] = useState(false);
  const { width } = useWindowDimensions();
  const isWide = width >= 768;
  const router = useRouter();
  const streamRef = useRef<{ agent: string; content: string } | null>(null);

  useEffect(() => {
    emit("join_broadcast");
    emit("join_viewer_chat");

    const offStart = on("agent_start", ({ agent }) => {
      setStreamingAgent(agent);
      setStreamingContent("");
      streamRef.current = { agent, content: "" };
    });

    const offToken = on("agent_token", ({ agent, token }) => {
      if (streamRef.current && streamRef.current.agent === agent) {
        streamRef.current.content += token;
        setStreamingContent(streamRef.current.content);
      }
    });

    const offDone = on("agent_done", ({ agent }) => {
      if (streamRef.current) {
        const { agent: a, content: c } = streamRef.current;
        setMessages((prev) => [
          { id: Date.now().toString(), agent: a, content: c },
          ...prev,
        ]);
        streamRef.current = null;
        setStreamingAgent(null);
        setStreamingContent("");
      }
    });

    const offChat = on("viewer_chat_message", ({ name, message }) => {
      setChatMessages((prev) => [
        { id: Date.now().toString(), name, message },
        ...prev,
      ]);
    });

    return () => { offStart(); offToken(); offDone(); offChat(); };
  }, [on, emit]);

  const handleSendChat = useCallback((name: string, message: string) => {
    emit("viewer_chat", { name, message });
  }, [emit]);

  const agentArea = (
    <View className="flex-1 bg-gray-950">
      <View className="px-4 py-3 border-b border-gray-800 flex-row justify-between items-center">
        <Text className="text-white font-bold text-lg">TalkTalk</Text>
        <Pressable
          className="bg-gray-800 rounded px-3 py-1"
          onPress={() => router.push("/room/new")}
        >
          <Text className="text-white text-sm">Private Room</Text>
        </Pressable>
      </View>
      <ThinkingIndicator agentName={streamingAgent} />
      {streamingAgent && (
        <AgentMessage agentName={streamingAgent} content={streamingContent} isStreaming />
      )}
      <FlatList
        data={messages}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <AgentMessage agentName={item.agent} content={item.content} />
        )}
        inverted
        className="flex-1"
      />
    </View>
  );

  if (isWide) {
    return (
      <View className="flex-1 flex-row">
        <View className="flex-1">{agentArea}</View>
        <View className="w-72 border-l border-gray-800">
          <ViewerChat messages={chatMessages} onSend={handleSendChat} />
        </View>
      </View>
    );
  }

  return (
    <View className="flex-1">
      {agentArea}
      <Pressable
        className="bg-gray-800 border-t border-gray-700 py-2 items-center"
        onPress={() => setChatVisible(!chatVisible)}
      >
        <Text className="text-gray-400 text-sm">
          {chatVisible ? "Hide Chat ▼" : "Viewer Chat ▲"}
        </Text>
      </Pressable>
      {chatVisible && (
        <View className="h-64">
          <ViewerChat messages={chatMessages} onSend={handleSendChat} />
        </View>
      )}
    </View>
  );
}
```

**Step 3: Start the app and verify the home screen works**

```bash
cd frontend
npx expo start
```

Press `w` for web. You should see the agent conversation streaming in. On wide screens, viewer chat is side by side. On narrow screens, it's collapsible.

**Step 4: Commit**

```bash
git add frontend/app/
git commit -m "feat: home screen with agent broadcast and viewer chat"
```

---

### Task 18: Private room screen

**Files:**
- Create: `frontend/app/room/[code].tsx`
- Create: `frontend/app/room/new.tsx`

**Step 1: Create the new room redirect screen**

```tsx
// frontend/app/room/new.tsx
import { useEffect } from "react";
import { View, Text } from "react-native";
import { useRouter } from "expo-router";
import { useSocket } from "../../hooks/useSocket";

export default function NewRoom() {
  const { on, emit } = useSocket();
  const router = useRouter();

  useEffect(() => {
    emit("create_room");
    const off = on("room_created", ({ code }) => {
      router.replace(`/room/${code}`);
    });
    return off;
  }, [on, emit, router]);

  return (
    <View className="flex-1 bg-gray-950 items-center justify-center">
      <Text className="text-white text-base">Creating room...</Text>
    </View>
  );
}
```

**Step 2: Create the private room screen**

```tsx
// frontend/app/room/[code].tsx
import { useState, useEffect, useRef, useCallback } from "react";
import { View, Text, TextInput, Pressable, FlatList, Share } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useSocket } from "../../hooks/useSocket";
import { AgentMessage } from "../../components/AgentMessage";
import { ThinkingIndicator } from "../../components/ThinkingIndicator";

type Message = { id: string; agent: string; content: string };

export default function RoomScreen() {
  const { code } = useLocalSearchParams<{ code: string }>();
  const { on, emit } = useSocket();
  const router = useRouter();
  const [messages, setMessages] = useState<Message[]>([]);
  const [streamingAgent, setStreamingAgent] = useState<string | null>(null);
  const [streamingContent, setStreamingContent] = useState("");
  const [input, setInput] = useState("");
  const streamRef = useRef<{ agent: string; content: string } | null>(null);

  useEffect(() => {
    if (!code) return;
    emit("join_room", { code });

    const offStart = on("agent_start", ({ agent, room }) => {
      if (room !== code) return;
      setStreamingAgent(agent);
      setStreamingContent("");
      streamRef.current = { agent, content: "" };
    });

    const offToken = on("agent_token", ({ agent, token, room }) => {
      if (room !== code) return;
      if (streamRef.current?.agent === agent) {
        streamRef.current.content += token;
        setStreamingContent(streamRef.current.content);
      }
    });

    const offDone = on("agent_done", ({ agent, room }) => {
      if (room !== code) return;
      if (streamRef.current) {
        const { agent: a, content: c } = streamRef.current;
        setMessages((prev) => [{ id: Date.now().toString(), agent: a, content: c }, ...prev]);
        streamRef.current = null;
        setStreamingAgent(null);
        setStreamingContent("");
      }
    });

    return () => { offStart(); offToken(); offDone(); emit("leave_room", { code }); };
  }, [code, on, emit]);

  const sendMessage = useCallback(() => {
    if (!input.trim() || !code) return;
    emit("viewer_message", { code, message: input.trim() });
    setInput("");
  }, [input, code, emit]);

  const shareRoom = useCallback(() => {
    Share.share({ message: `Join my TalkTalk room! Code: ${code}` });
  }, [code]);

  return (
    <View className="flex-1 bg-gray-950">
      <View className="px-4 py-3 border-b border-gray-800 flex-row items-center justify-between">
        <Pressable onPress={() => router.back()}>
          <Text className="text-blue-400 text-sm">← Back</Text>
        </Pressable>
        <Pressable onPress={shareRoom}>
          <Text className="text-white font-bold text-base">Room: {code}</Text>
        </Pressable>
        <Text className="text-gray-500 text-xs w-12 text-right">tap to share</Text>
      </View>

      <ThinkingIndicator agentName={streamingAgent} />
      {streamingAgent && (
        <AgentMessage agentName={streamingAgent} content={streamingContent} isStreaming />
      )}
      <FlatList
        data={messages}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => <AgentMessage agentName={item.agent} content={item.content} />}
        inverted
        className="flex-1"
      />

      <View className="flex-row px-4 py-3 border-t border-gray-800">
        <TextInput
          className="flex-1 bg-gray-800 text-white rounded px-3 py-2 mr-2"
          placeholder="Nudge the conversation..."
          placeholderTextColor="#6B7280"
          value={input}
          onChangeText={setInput}
          onSubmitEditing={sendMessage}
          maxLength={200}
        />
        <Pressable className="bg-blue-600 rounded px-4 py-2 justify-center" onPress={sendMessage}>
          <Text className="text-white font-bold">Send</Text>
        </Pressable>
      </View>
    </View>
  );
}
```

**Step 3: Verify the full flow**

1. Open the app in browser (`npx expo start` → `w`)
2. Click "Private Room" — a room code appears in the URL
3. Type a message — agents should acknowledge it in their conversation
4. Go back to home — broadcast continues independently

**Step 4: Commit**

```bash
git add frontend/app/room/
git commit -m "feat: private room screen with viewer interaction"
```

---

## Final Verification

**Step 1: Run all backend tests**

```bash
cd backend
pytest -v
```
Expected: all tests pass

**Step 2: Run the full stack**

Terminal 1:
```bash
ollama serve
```

Terminal 2:
```bash
cd backend && uvicorn main:app --reload
```

Terminal 3:
```bash
cd frontend && npx expo start
```

**Step 3: Manual test checklist**

- [ ] Home screen loads and shows agents talking
- [ ] Messages stream in token by token
- [ ] Thinking indicator appears between messages
- [ ] Viewer chat sends and receives messages on home screen
- [ ] Wide screen shows side-by-side layout
- [ ] Mobile shows collapsible chat
- [ ] "Private Room" button creates a new room with a code
- [ ] Typing in private room nudges agents
- [ ] Room code share works

**Step 4: Final commit**

```bash
git add .
git commit -m "feat: talktalk MVP complete"
```
