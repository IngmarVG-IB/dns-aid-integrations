"""Tests for the OpenAI Agents SDK tools and handoffs, driven by a scripted model."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, patch

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call
from dns_aid import AgentRecord, DiscoveryResult, Protocol

from openai_agents_dns_aid import DnsAidHandoffResolver, discover_agents

FOUND = DiscoveryResult(
    query="_index._agents.example.com",
    domain="example.com",
    agents=[
        AgentRecord(
            name="billing",
            domain="example.com",
            protocol=Protocol.MCP,
            target_host="billing.example.com",
            capabilities=["invoices", "payments"],
            description="Billing agent",
        ),
        AgentRecord(
            name="tech-support",
            domain="example.com",
            protocol=Protocol.MCP,
            target_host="support.example.com",
        ),
    ],
)


async def run(agent: Agent, *steps):
    model = ScriptedModel([[step] for step in steps])
    config = RunConfig(model=model, tracing_disabled=True)
    result = await Runner.run(agent, "Help me with an invoice", run_config=config)
    model.assert_complete()
    return result


async def test_agent_calls_discover_agents() -> None:
    arguments = {"domain": "example.com", "protocol": "mcp", "name": None, "require_dnssec": False}
    with patch("dns_aid.discover", new=AsyncMock(return_value=FOUND)) as discover:
        result = await run(
            Agent(name="orchestrator", tools=[discover_agents]),
            function_call("discover_agents", arguments, call_id="1"),
            assistant_message("done"),
        )
    discover.assert_awaited_once_with(**arguments)
    output = next(item.output for item in result.new_items if item.type == "tool_call_output_item")
    assert [agent["name"] for agent in json.loads(output)["agents"]] == ["billing", "tech-support"]


async def test_agent_hands_off_to_a_discovered_agent() -> None:
    with patch("dns_aid.discover", new=AsyncMock(return_value=FOUND)):
        handoffs = await DnsAidHandoffResolver().resolve_handoffs("example.com", protocol="mcp")

    assert [h.tool_name for h in handoffs] == ["transfer_to_billing", "transfer_to_tech_support"]
    assert [h.tool_description for h in handoffs] == ["Billing agent", "Hand off to tech-support"]

    result = await run(
        Agent(name="orchestrator", handoffs=handoffs),
        function_call("transfer_to_billing", {}, call_id="1"),
        assistant_message("done"),
    )
    assert result.last_agent.name == "billing"
    assert "https://billing.example.com:443" in result.last_agent.instructions
    assert "invoices, payments" in result.last_agent.instructions
