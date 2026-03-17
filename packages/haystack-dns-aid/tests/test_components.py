"""Unit tests for Haystack DNS-AID components."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch


class TestDnsAidDiscoverer:
    def test_run(self) -> None:
        mock_result = MagicMock()
        mock_result.model_dump.return_value = {
            "domain": "example.com",
            "agents": [{"name": "agent-1"}],
            "count": 1,
        }
        with patch("dns_aid.discover", new_callable=AsyncMock, return_value=mock_result):
            from haystack_dns_aid import DnsAidDiscoverer

            comp = DnsAidDiscoverer(domain="example.com")
            output = comp.run()
        parsed = json.loads(output["agents"])
        assert parsed["count"] == 1

    def test_serialization(self) -> None:
        from haystack_dns_aid import DnsAidDiscoverer

        comp = DnsAidDiscoverer(domain="example.com", protocol="mcp")
        d = comp.to_dict()
        restored = DnsAidDiscoverer.from_dict(d)
        assert restored.domain == "example.com"
        assert restored.protocol == "mcp"


class TestDnsAidPublisher:
    def test_run(self) -> None:
        mock_result = MagicMock()
        mock_result.model_dump.return_value = {"success": True}
        with patch("dns_aid.publish", new_callable=AsyncMock, return_value=mock_result):
            from haystack_dns_aid import DnsAidPublisher

            comp = DnsAidPublisher()
            output = comp.run(name="test", domain="example.com", endpoint="mcp.example.com")
        parsed = json.loads(output["result"])
        assert parsed["success"] is True
