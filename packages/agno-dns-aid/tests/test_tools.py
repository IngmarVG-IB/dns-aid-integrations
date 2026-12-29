"""Tests for the Agno toolkits, called the way an Agno agent calls them."""

import json
from unittest.mock import AsyncMock, patch

from agno.tools.function import FunctionCall
from dns_aid import DiscoveryResult
from dns_aid.backends.mock import MockBackend

from agno_dns_aid import DnsAidDiscoverTool, DnsAidPublishTool, DnsAidUnpublishTool


def get_function(toolkit, name):
    function = toolkit.functions[name]
    function.process_entrypoint()
    return function


def call(toolkit, function, **arguments):
    function = get_function(toolkit, function)
    execution = FunctionCall(function=function, arguments=arguments).execute()
    assert execution.status == "success", execution.error
    return json.loads(execution.result)


def test_discover():
    found = DiscoveryResult(query="_index._agents.example.com", domain="example.com")
    with patch("dns_aid.discover", new=AsyncMock(return_value=found)) as discover:
        result = call(
            DnsAidDiscoverTool(), "discover_agents", domain="example.com", protocol="mcp"
        )
    assert result["domain"] == "example.com"
    discover.assert_awaited_once_with(
        domain="example.com", protocol="mcp", name=None, require_dnssec=False
    )


def test_publish_then_unpublish():
    backend = MockBackend()
    published = call(
        DnsAidPublishTool(backend=backend),
        "publish_agent",
        name="billing",
        domain="example.com",
        endpoint="mcp.example.com",
        capabilities=["invoices"],
    )
    assert published["success"] is True
    assert published["agent"]["capabilities"] == ["invoices"]

    removed = call(
        DnsAidUnpublishTool(backend=backend),
        "unpublish_agent",
        name="billing",
        domain="example.com",
    )
    assert removed["success"] is True


def test_model_is_told_endpoint_is_required():
    function = get_function(DnsAidPublishTool(), "publish_agent")
    assert set(function.parameters["required"]) == {"name", "domain", "endpoint"}
