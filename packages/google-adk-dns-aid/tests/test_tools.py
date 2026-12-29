"""Unit tests for Google ADK DNS-AID tools."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from google_adk_dns_aid.a2a_bridge import a2a_agent_from_record
from google_adk_dns_aid.tools import get_dns_aid_tools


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


def parameters(tool) -> dict:
    return tool._get_declaration().parameters_json_schema


class TestGetDnsAidTools:
    async def test_bound_backend_reaches_dns_aid(self) -> None:
        tools = {tool.name: tool for tool in get_dns_aid_tools(backend_name="mock")}
        assert set(tools) == {"discover_agents", "publish_agent", "unpublish_agent"}

        published = await tools["publish_agent"].run_async(
            args={
                "agent_name": "billing",
                "domain": "example.com",
                "endpoint": "mcp.example.com",
                "backend_name": "route53",  # the model cannot switch backends
            },
            tool_context=MagicMock(),
        )
        assert json.loads(published)["success"] is True
        assert json.loads(published)["backend"] == "mock"

        removed = await tools["unpublish_agent"].run_async(
            args={"agent_name": "missing", "domain": "example.com"}, tool_context=MagicMock()
        )
        assert json.loads(removed)["success"] is False

    def test_binding_only_hides_backend_name(self) -> None:
        for bound, plain in zip(get_dns_aid_tools("mock"), get_dns_aid_tools(), strict=True):
            expected = dict(parameters(plain)["properties"])
            expected.pop("backend_name", None)
            assert parameters(bound)["properties"] == expected

    @pytest.mark.parametrize("backend_name", [None, "mock"])
    def test_model_is_told_endpoint_is_required(self, backend_name: str | None) -> None:
        publish = get_dns_aid_tools(backend_name)[1]
        assert set(parameters(publish)["required"]) == {"agent_name", "domain", "endpoint"}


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
