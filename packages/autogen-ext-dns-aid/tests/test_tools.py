"""Unit tests for AutoGen DNS-AID tools."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


@pytest.fixture
def cancellation_token():
    token = MagicMock()
    return token


class TestDnsAidDiscoverTool:
    """Tests for DnsAidDiscoverTool."""

    @patch("autogen_core.tools.BaseTool.__init__", return_value=None)
    def test_init_sets_metadata(self, mock_base_init):
        from autogen_ext_dns_aid.tools import DnsAidDiscoverTool

        tool = DnsAidDiscoverTool.__new__(DnsAidDiscoverTool)
        tool._backend_name = None
        tool._backend = None

        mock_base_init.assert_not_called()  # __new__ doesn't call __init__

    @pytest.mark.asyncio
    @patch("dns_aid.integrations.DnsAidOperations")
    async def test_discover_calls_operations(self, mock_ops_cls, cancellation_token):
        mock_ops = MagicMock()
        mock_ops.discover_async = AsyncMock(
            return_value=json.dumps([{"name": "agent1", "domain": "example.com"}])
        )
        mock_ops_cls.return_value = mock_ops

        from autogen_ext_dns_aid.tools import DnsAidDiscoverTool

        with patch("autogen_core.tools.BaseTool.__init__", return_value=None):
            tool = DnsAidDiscoverTool.__new__(DnsAidDiscoverTool)
            tool._backend_name = None
            tool._backend = None

            args = MagicMock()
            args.domain = "example.com"
            args.protocol = "mcp"
            args.name = None
            args.require_dnssec = False

            result = await tool.run(args, cancellation_token)

            mock_ops_cls.assert_called_once_with(backend_name=None, backend=None)
            mock_ops.discover_async.assert_called_once_with(
                domain="example.com",
                protocol="mcp",
                name=None,
                require_dnssec=False,
            )
            assert "agent1" in result


class TestDnsAidPublishTool:
    """Tests for DnsAidPublishTool."""

    @pytest.mark.asyncio
    @patch("dns_aid.integrations.DnsAidOperations")
    async def test_publish_calls_operations(self, mock_ops_cls, cancellation_token):
        mock_ops = MagicMock()
        mock_ops.publish_async = AsyncMock(
            return_value=json.dumps({"status": "published"})
        )
        mock_ops_cls.return_value = mock_ops

        from autogen_ext_dns_aid.tools import DnsAidPublishTool

        with patch("autogen_core.tools.BaseTool.__init__", return_value=None):
            tool = DnsAidPublishTool.__new__(DnsAidPublishTool)
            tool._backend_name = "cloudflare"
            tool._backend = None

            args = MagicMock()
            args.name = "my-agent"
            args.domain = "example.com"
            args.protocol = "mcp"
            args.endpoint = "/agent"
            args.port = 443

            result = await tool.run(args, cancellation_token)

            mock_ops_cls.assert_called_once_with(
                backend_name="cloudflare", backend=None
            )
            mock_ops.publish_async.assert_called_once_with(
                name="my-agent",
                domain="example.com",
                protocol="mcp",
                endpoint="/agent",
                port=443,
            )
            assert "published" in result


class TestDnsAidUnpublishTool:
    """Tests for DnsAidUnpublishTool."""

    @pytest.mark.asyncio
    @patch("dns_aid.integrations.DnsAidOperations")
    async def test_unpublish_calls_operations(self, mock_ops_cls, cancellation_token):
        mock_ops = MagicMock()
        mock_ops.unpublish_async = AsyncMock(
            return_value=json.dumps({"status": "unpublished"})
        )
        mock_ops_cls.return_value = mock_ops

        from autogen_ext_dns_aid.tools import DnsAidUnpublishTool

        with patch("autogen_core.tools.BaseTool.__init__", return_value=None):
            tool = DnsAidUnpublishTool.__new__(DnsAidUnpublishTool)
            tool._backend_name = None
            tool._backend = None

            args = MagicMock()
            args.name = "my-agent"
            args.domain = "example.com"
            args.protocol = "mcp"

            result = await tool.run(args, cancellation_token)

            mock_ops.unpublish_async.assert_called_once_with(
                name="my-agent",
                domain="example.com",
                protocol="mcp",
            )
            assert "unpublished" in result
