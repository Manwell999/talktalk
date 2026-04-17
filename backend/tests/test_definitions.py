from agents.definitions import AGENTS, get_agent

def test_agents_have_required_fields():
    for agent in AGENTS:
        assert "name" in agent
        assert "color" in agent
        assert "system_prompt" in agent

def test_get_agent_by_name():
    agent = get_agent("Atlas")
    assert agent["name"] == "Atlas"

def test_get_agent_unknown_returns_none():
    assert get_agent("Unknown") is None
