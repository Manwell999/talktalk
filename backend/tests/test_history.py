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
