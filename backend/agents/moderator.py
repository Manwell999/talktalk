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
