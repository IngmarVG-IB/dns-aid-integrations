"""Tests for the CrewAI tools, called the way a CrewAI agent calls them."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, patch

import pytest
from dns_aid import DiscoveryResult
from dns_aid.backends.mock import MockBackend

from crewai_dns_aid import DnsAidDiscoverTool, DnsAidPublishTool, DnsAidToolset

AGENT = {"name": "billing", "domain": "example.com"}


def test_discover() -> None:
    found = DiscoveryResult(query="_index._agents.example.com", domain="example.com")
    with patch("dns_aid.discover", new=AsyncMock(return_value=found)) as discover:
        result = json.loads(DnsAidDiscoverTool().run(domain="example.com", protocol="mcp"))
    assert result["domain"] == "example.com"
    discover.assert_awaited_once_with(
        domain="example.com", protocol="mcp", name=None, require_dnssec=False
    )


def test_toolset_publishes_and_unpublishes_with_one_backend() -> None:
    tools = {tool.name: tool for tool in DnsAidToolset(backend=MockBackend()).get_tools()}
    assert set(tools) == {"dns_aid_publish", "dns_aid_discover", "dns_aid_unpublish"}

    published = json.loads(
        tools["dns_aid_publish"].run(
            **AGENT, endpoint="mcp.example.com", capabilities=["invoices"]
        )
    )
    assert published["success"] is True
    assert published["agent"]["capabilities"] == ["invoices"]

    unpublish = tools["dns_aid_unpublish"]
    assert json.loads(unpublish.run(**AGENT))["success"] is True
    assert json.loads(unpublish.run(**AGENT))["success"] is False


async def test_async_crew() -> None:
    tool = DnsAidPublishTool(backend_name="mock").to_structured_tool()
    result = json.loads(await tool.ainvoke({**AGENT, "endpoint": "mcp.example.com"}))
    assert result["success"] is True


@pytest.mark.parametrize("name", ["dns_aid_publish", "dns_aid_unpublish"])
def test_dns_writes_are_never_cached(name: str) -> None:
    # CrewAI would otherwise answer a repeated call without touching DNS.
    tool = next(tool for tool in DnsAidToolset().get_tools() if tool.name == name)
    assert tool.cache_function(AGENT, '{"success": true}') is False
