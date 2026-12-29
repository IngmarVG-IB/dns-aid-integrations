"""Runs the DSPy example with a scripted model and no DNS queries."""

import json
from unittest.mock import AsyncMock, patch

import dspy
from dns_aid import AgentRecord, DiscoveryResult, Protocol
from dspy.utils import DummyLM
from dspy_dns_aid import AgentDiscoveryModule

FOUND = DiscoveryResult(
    query="_index._agents.example.com",
    domain="example.com",
    agents=[
        AgentRecord(
            name="billing",
            domain="example.com",
            protocol=Protocol.MCP,
            target_host="billing.example.com",
        )
    ],
)


def turn(thought: str, tool: str, args: dict) -> dict:
    return {
        "next_thought": thought,
        "tool_calls": json.dumps({"tool_calls": [{"name": tool, "args": args}]}),
    }


def test_module_discovers_agents_and_returns_the_answer():
    lm = DummyLM(
        [
            turn("search", "dns_aid_discover", {"domain": "example.com", "protocol": "mcp"}),
            turn("done", "submit", {"answer": "billing"}),
        ]
    )
    with (
        dspy.context(lm=lm),
        patch("dns_aid.discover", new=AsyncMock(return_value=FOUND)) as discover,
    ):
        answer = AgentDiscoveryModule()("Find MCP agents at example.com")

    assert answer == "billing"
    discover.assert_awaited_once_with(domain="example.com", protocol="mcp")
    assert "billing.example.com" in str(lm.history[-1]["messages"])
