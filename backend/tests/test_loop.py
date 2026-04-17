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
