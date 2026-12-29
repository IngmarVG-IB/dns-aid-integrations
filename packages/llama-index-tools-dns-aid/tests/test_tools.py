"""Tests for the LlamaIndex tools, called the way a LlamaIndex agent calls them."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, patch

from dns_aid import DiscoveryResult
from dns_aid.backends.mock import MockBackend

from llama_index_tools_dns_aid import DnsAidToolSpec


def get_tools(**kwargs) -> dict:
    return {tool.metadata.name: tool for tool in DnsAidToolSpec(**kwargs).to_tool_list()}


def parse(output) -> dict:
    assert not output.is_error
    return json.loads(output.content)


def test_discover() -> None:
    found = DiscoveryResult(query="_index._agents.example.com", domain="example.com")
    with patch("dns_aid.discover", new=AsyncMock(return_value=found)) as discover:
        result = parse(get_tools()["dns_aid_discover"].call(domain="example.com", protocol="mcp"))
    assert result["domain"] == "example.com"
    discover.assert_awaited_once_with(
        domain="example.com", protocol="mcp", name=None, require_dnssec=False
    )


async def test_publish_then_unpublish_from_an_async_agent() -> None:
    tools = get_tools(backend=MockBackend())
    published = parse(
        await tools["dns_aid_publish"].acall(
            name="billing",
            domain="example.com",
            endpoint="mcp.example.com",
            capabilities=["invoices"],
        )
    )
    assert published["success"] is True
    assert published["agent"]["capabilities"] == ["invoices"]

    removed = parse(await tools["dns_aid_unpublish"].acall(name="billing", domain="example.com"))
    assert removed["success"] is True


def test_model_is_told_endpoint_is_required() -> None:
    schema = get_tools()["dns_aid_publish"].metadata.get_parameters_dict()
    assert set(schema["required"]) == {"name", "domain", "endpoint"}
