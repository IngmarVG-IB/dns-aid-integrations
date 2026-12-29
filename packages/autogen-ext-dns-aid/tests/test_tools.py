"""Tests for the AutoGen tools, called the way an AutoGen agent calls them."""

import json
from unittest.mock import AsyncMock, patch

from autogen_core import CancellationToken
from dns_aid import DiscoveryResult
from dns_aid.backends.mock import MockBackend

from autogen_ext_dns_aid import DnsAidDiscoverTool, DnsAidPublishTool, DnsAidUnpublishTool


async def call(tool, **arguments):
    return json.loads(await tool.run_json(arguments, CancellationToken()))


async def test_discover():
    found = DiscoveryResult(query="_index._agents.example.com", domain="example.com")
    with patch("dns_aid.discover", new=AsyncMock(return_value=found)) as discover:
        result = await call(DnsAidDiscoverTool(), domain="example.com", protocol="mcp")
    assert result["domain"] == "example.com"
    discover.assert_awaited_once_with(
        domain="example.com", protocol="mcp", name=None, require_dnssec=False
    )


async def test_publish_then_unpublish():
    backend = MockBackend()
    published = await call(
        DnsAidPublishTool(backend=backend),
        name="billing",
        domain="example.com",
        endpoint="mcp.example.com",
        capabilities=["invoices"],
    )
    assert published["success"] is True
    assert published["agent"]["capabilities"] == ["invoices"]

    removed = await call(DnsAidUnpublishTool(backend=backend), name="billing", domain="example.com")
    assert removed["success"] is True


def test_schema():
    schema = DnsAidPublishTool().schema
    assert schema["name"] == "dns_aid_publish"
    assert set(schema["parameters"]["required"]) == {"name", "domain", "endpoint"}
