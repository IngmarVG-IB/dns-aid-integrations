"""Unit tests for CrewAI DNS-AID tools."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from crewai_dns_aid.tools import (
    DnsAidDiscoverTool,
    DnsAidPublishTool,
    DnsAidToolset,
    DnsAidUnpublishTool,
)


class TestDnsAidDiscoverTool:
    def test_instantiation(self) -> None:
        tool = DnsAidDiscoverTool()
        assert tool.name == "dns_aid_discover"

    def test_run_calls_discover(self) -> None:
        mock_result = MagicMock()
        mock_result.model_dump.return_value = {
            "domain": "example.com",
            "agents": [{"name": "agent-1"}],
            "count": 1,
        }
        with patch("dns_aid.discover", new_callable=AsyncMock, return_value=mock_result):
            tool = DnsAidDiscoverTool()
            result = tool._run(domain="example.com", protocol="mcp")
        parsed = json.loads(result)
        assert parsed["count"] == 1


class TestDnsAidPublishTool:
    def test_instantiation(self) -> None:
        tool = DnsAidPublishTool()
        assert tool.name == "dns_aid_publish"

    def test_instantiation_with_backend(self) -> None:
        tool = DnsAidPublishTool(backend_name="route53")
        assert tool.backend_name == "route53"

    def test_run_calls_publish(self) -> None:
        mock_result = MagicMock()
        mock_result.model_dump.return_value = {"success": True}
        with patch("dns_aid.publish", new_callable=AsyncMock, return_value=mock_result):
            tool = DnsAidPublishTool()
            result = tool._run(
                name="test-agent",
                domain="example.com",
                endpoint="mcp.example.com",
            )
        parsed = json.loads(result)
        assert parsed["success"] is True


class TestDnsAidUnpublishTool:
    def test_instantiation(self) -> None:
        tool = DnsAidUnpublishTool()
        assert tool.name == "dns_aid_unpublish"

    def test_run_success(self) -> None:
        with patch("dns_aid.unpublish", new_callable=AsyncMock, return_value=True):
            tool = DnsAidUnpublishTool()
            result = tool._run(name="old-agent", domain="example.com")
        parsed = json.loads(result)
        assert parsed["success"] is True

    def test_run_not_found(self) -> None:
        with patch("dns_aid.unpublish", new_callable=AsyncMock, return_value=False):
            tool = DnsAidUnpublishTool()
            result = tool._run(name="missing", domain="example.com")
        parsed = json.loads(result)
        assert parsed["success"] is False


class TestDnsAidToolset:
    def test_get_tools_returns_three(self) -> None:
        toolset = DnsAidToolset()
        tools = toolset.get_tools()
        assert len(tools) == 3
        names = {t.name for t in tools}
        assert names == {"dns_aid_publish", "dns_aid_discover", "dns_aid_unpublish"}

    def test_passes_backend(self) -> None:
        mock = MagicMock()
        toolset = DnsAidToolset(backend=mock)
        tools = toolset.get_tools()
        publish = next(t for t in tools if t.name == "dns_aid_publish")
        assert publish.backend is mock
