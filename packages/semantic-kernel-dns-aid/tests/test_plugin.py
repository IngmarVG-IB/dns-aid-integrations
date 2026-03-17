"""Unit tests for Semantic Kernel DNS-AID plugin."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


class TestDnsAidPlugin:
    """Tests for DnsAidPlugin."""

    @patch("dns_aid.integrations.DnsAidOperations")
    def test_init_creates_operations(self, mock_ops_cls):
        from semantic_kernel_dns_aid.plugin import DnsAidPlugin

        plugin = DnsAidPlugin(backend_name="cloudflare")

        mock_ops_cls.assert_called_once_with(
            backend_name="cloudflare", backend=None
        )

    @pytest.mark.asyncio
    @patch("dns_aid.integrations.DnsAidOperations")
    async def test_discover_agents(self, mock_ops_cls):
        mock_ops = MagicMock()
        mock_ops.discover_async = AsyncMock(
            return_value=json.dumps(
                [{"name": "agent1", "domain": "example.com", "protocol": "mcp"}]
            )
        )
        mock_ops_cls.return_value = mock_ops

        from semantic_kernel_dns_aid.plugin import DnsAidPlugin

        plugin = DnsAidPlugin()
        result = await plugin.discover_agents(
            domain="example.com", protocol="mcp"
        )

        mock_ops.discover_async.assert_called_once_with(
            domain="example.com",
            protocol="mcp",
            name=None,
            require_dnssec=False,
        )
        assert "agent1" in result

    @pytest.mark.asyncio
    @patch("dns_aid.integrations.DnsAidOperations")
    async def test_publish_agent(self, mock_ops_cls):
        mock_ops = MagicMock()
        mock_ops.publish_async = AsyncMock(
            return_value=json.dumps({"status": "published"})
        )
        mock_ops_cls.return_value = mock_ops

        from semantic_kernel_dns_aid.plugin import DnsAidPlugin

        plugin = DnsAidPlugin()
        result = await plugin.publish_agent(
            name="my-agent",
            domain="example.com",
            protocol="mcp",
            endpoint="/agent",
            port=443,
        )

        mock_ops.publish_async.assert_called_once_with(
            name="my-agent",
            domain="example.com",
            protocol="mcp",
            endpoint="/agent",
            port=443,
        )
        assert "published" in result

    @pytest.mark.asyncio
    @patch("dns_aid.integrations.DnsAidOperations")
    async def test_unpublish_agent(self, mock_ops_cls):
        mock_ops = MagicMock()
        mock_ops.unpublish_async = AsyncMock(
            return_value=json.dumps({"status": "unpublished"})
        )
        mock_ops_cls.return_value = mock_ops

        from semantic_kernel_dns_aid.plugin import DnsAidPlugin

        plugin = DnsAidPlugin()
        result = await plugin.unpublish_agent(
            name="my-agent",
            domain="example.com",
            protocol="mcp",
        )

        mock_ops.unpublish_async.assert_called_once_with(
            name="my-agent",
            domain="example.com",
            protocol="mcp",
        )
        assert "unpublished" in result

    @pytest.mark.asyncio
    @patch("dns_aid.integrations.DnsAidOperations")
    async def test_discover_with_defaults(self, mock_ops_cls):
        mock_ops = MagicMock()
        mock_ops.discover_async = AsyncMock(return_value="[]")
        mock_ops_cls.return_value = mock_ops

        from semantic_kernel_dns_aid.plugin import DnsAidPlugin

        plugin = DnsAidPlugin()
        result = await plugin.discover_agents(domain="example.com")

        mock_ops.discover_async.assert_called_once_with(
            domain="example.com",
            protocol=None,
            name=None,
            require_dnssec=False,
        )
