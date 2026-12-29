"""Tests for the Haystack components, run inside a Pipeline."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, patch

import pytest
from dns_aid import DiscoveryResult
from haystack import Pipeline

from haystack_dns_aid import DnsAidDiscoverer, DnsAidPublisher


def reload(pipeline: Pipeline) -> Pipeline:
    # Haystack only loads third-party components from modules the caller allows.
    return Pipeline.from_dict(pipeline.to_dict(), allowed_modules=["haystack_dns_aid.components"])


class TestDnsAidDiscoverer:
    def test_runs_in_a_reloaded_pipeline(self) -> None:
        pipeline = Pipeline()
        pipeline.add_component("discoverer", DnsAidDiscoverer(domain="example.com", protocol="mcp"))
        pipeline = reload(pipeline)

        found = DiscoveryResult(query="_index._agents.example.com", domain="example.com")
        with patch("dns_aid.discover", new=AsyncMock(return_value=found)) as discover:
            output = pipeline.run({"discoverer": {}})

        assert json.loads(output["discoverer"]["agents"])["domain"] == "example.com"
        discover.assert_awaited_once_with(
            domain="example.com", protocol="mcp", name=None, require_dnssec=False
        )

    def test_missing_domain_is_an_error(self) -> None:
        with pytest.raises(ValueError, match="domain"):
            DnsAidDiscoverer().run()


class TestDnsAidPublisher:
    def test_runs_in_a_reloaded_pipeline(self) -> None:
        pipeline = Pipeline()
        pipeline.add_component("publisher", DnsAidPublisher(backend_name="mock"))
        pipeline = reload(pipeline)

        output = pipeline.run(
            {
                "publisher": {
                    "name": "billing",
                    "domain": "example.com",
                    "endpoint": "mcp.example.com",
                }
            }
        )
        result = json.loads(output["publisher"]["result"])
        assert result["success"] is True
        assert result["agent"]["target_host"] == "mcp.example.com"

    def test_endpoint_is_a_required_input(self) -> None:
        pipeline = Pipeline()
        pipeline.add_component("publisher", DnsAidPublisher())
        inputs = pipeline.inputs()["publisher"]
        assert inputs["endpoint"]["is_mandatory"] is True
