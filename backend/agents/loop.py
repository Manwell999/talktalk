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
