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
