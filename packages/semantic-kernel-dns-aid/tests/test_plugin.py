"""Tests for the Semantic Kernel plugin, invoked through a Kernel."""

import json
from unittest.mock import AsyncMock, patch

import pytest
from dns_aid import DiscoveryResult
from dns_aid.backends.mock import MockBackend
from semantic_kernel import Kernel

from semantic_kernel_dns_aid import DnsAidPlugin


@pytest.fixture
def kernel():
    kernel = Kernel()
    kernel.add_plugin(DnsAidPlugin(backend=MockBackend()), plugin_name="dns_aid")
    return kernel


async def call(kernel, function, **arguments):
    result = await kernel.invoke(plugin_name="dns_aid", function_name=function, **arguments)
    return json.loads(str(result))


async def test_discover(kernel):
    found = DiscoveryResult(query="_index._agents.example.com", domain="example.com")
    with patch("dns_aid.discover", new=AsyncMock(return_value=found)) as discover:
        result = await call(kernel, "discover_agents", domain="example.com", protocol="mcp")
    assert result["domain"] == "example.com"
    discover.assert_awaited_once_with(
        domain="example.com", protocol="mcp", name=None, require_dnssec=False
    )


async def test_publish_then_unpublish(kernel):
    published = await call(
        kernel,
        "publish_agent",
        name="billing",
        domain="example.com",
        endpoint="mcp.example.com",
        capabilities=["invoices"],
    )
    assert published["success"] is True
    assert published["agent"]["capabilities"] == ["invoices"]

    removed = await call(kernel, "unpublish_agent", name="billing", domain="example.com")
    assert removed["success"] is True


def test_model_is_told_endpoint_is_required(kernel):
    parameters = kernel.get_function("dns_aid", "publish_agent").metadata.parameters
    assert {p.name for p in parameters if p.is_required} == {"name", "domain", "endpoint"}
