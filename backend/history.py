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
