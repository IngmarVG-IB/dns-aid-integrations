"""Unit tests for Google ADK DNS-AID tools."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from google_adk_dns_aid.a2a_bridge import a2a_agent_from_record


class TestDiscoverAgents:
    @pytest.mark.asyncio
    async def test_calls_dns_aid(self) -> None:
        mock_result = MagicMock()
        mock_result.model_dump.return_value = {
            "domain": "example.com",
            "agents": [{"name": "agent-1"}],
            "count": 1,
        }
        with patch("dns_aid.discover", new_callable=AsyncMock, return_value=mock_result):
            from google_adk_dns_aid.tools import discover_agents

            result = await discover_agents(domain="example.com", protocol="mcp")
        parsed = json.loads(result)
        assert parsed["count"] == 1


class TestA2ABridge:
    @pytest.mark.asyncio
    async def test_a2a_agent_from_record(self) -> None:
        from dns_aid.core.models import Protocol

        record = MagicMock()
        record.name = "billing"
        record.protocol = Protocol.A2A
        record.endpoint_url = "https://billing.example.com"
        record.capabilities = ["invoices"]
        record.description = "Billing agent"

        result = await a2a_agent_from_record(record)
        assert result["protocol"] == "a2a"
        assert result["a2a_card_url"] == "https://billing.example.com/.well-known/agent-card.json"

    @pytest.mark.asyncio
    async def test_rejects_non_a2a(self) -> None:
        from dns_aid.core.models import Protocol

        record = MagicMock()
        record.name = "agent"
        record.protocol = Protocol.MCP

        with pytest.raises(ValueError, match="not A2A"):
            await a2a_agent_from_record(record)
