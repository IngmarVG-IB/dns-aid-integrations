"""Unit tests for OpenAI Agents SDK DNS-AID tools."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


class TestDiscoverAgents:
    @pytest.mark.asyncio
    async def test_calls_dns_aid_discover(self) -> None:
        mock_result = MagicMock()
        mock_result.model_dump.return_value = {
            "domain": "example.com",
            "agents": [{"name": "agent-1"}],
            "count": 1,
        }
        with patch("dns_aid.discover", new_callable=AsyncMock, return_value=mock_result):
            from openai_agents_dns_aid.tools import discover_agents

            # function_tool wraps the function; call the underlying
            result = await discover_agents.on_invoke_tool(
                {"domain": "example.com", "protocol": "mcp"}
            )
        parsed = json.loads(result)
        assert parsed["count"] == 1


class TestDnsAidHandoffResolver:
    @pytest.mark.asyncio
    async def test_resolve_handoffs(self) -> None:
        mock_agent = MagicMock()
        mock_agent.name = "billing"
        mock_agent.endpoint_url = "https://billing.example.com"
        mock_agent.capabilities = ["invoices", "payments"]
        mock_agent.description = "Billing agent"

        mock_result = MagicMock()
        mock_result.agents = [mock_agent]

        with patch("dns_aid.discover", new_callable=AsyncMock, return_value=mock_result):
            from openai_agents_dns_aid.handoff_resolver import DnsAidHandoffResolver

            resolver = DnsAidHandoffResolver()
            handoffs = await resolver.resolve_handoffs("agents.example.com")

        assert len(handoffs) == 1
        assert handoffs[0].description == "Billing agent"
