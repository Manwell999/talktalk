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
