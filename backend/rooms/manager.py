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
