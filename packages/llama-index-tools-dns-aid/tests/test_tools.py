"""Unit tests for LlamaIndex DNS-AID tools."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch


class TestDnsAidToolSpec:
    def test_discover(self) -> None:
        mock_result = MagicMock()
        mock_result.model_dump.return_value = {
            "domain": "example.com",
            "agents": [{"name": "agent-1"}],
            "count": 1,
        }
        with patch("dns_aid.discover", new_callable=AsyncMock, return_value=mock_result):
            from llama_index_tools_dns_aid import DnsAidToolSpec

            spec = DnsAidToolSpec()
            result = spec.discover_agents(domain="example.com")
        parsed = json.loads(result)
        assert parsed["count"] == 1

    def test_publish(self) -> None:
        mock_result = MagicMock()
        mock_result.model_dump.return_value = {"success": True}
        with patch("dns_aid.publish", new_callable=AsyncMock, return_value=mock_result):
            from llama_index_tools_dns_aid import DnsAidToolSpec

            spec = DnsAidToolSpec()
            result = spec.publish_agent(name="test", domain="example.com", endpoint="mcp.example.com")
        parsed = json.loads(result)
        assert parsed["success"] is True

    def test_unpublish(self) -> None:
        with patch("dns_aid.unpublish", new_callable=AsyncMock, return_value=True):
            from llama_index_tools_dns_aid import DnsAidToolSpec

            spec = DnsAidToolSpec()
            result = spec.unpublish_agent(name="old", domain="example.com")
        parsed = json.loads(result)
        assert parsed["success"] is True
