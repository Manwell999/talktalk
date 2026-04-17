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
