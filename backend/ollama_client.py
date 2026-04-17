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
