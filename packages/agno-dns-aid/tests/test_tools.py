"""Unit tests for Agno DNS-AID tools."""

import json
from unittest.mock import MagicMock, patch

import pytest


class TestDnsAidDiscoverTool:
    """Tests for DnsAidDiscoverTool."""

    def test_init_registers_discover(self):
        with patch("agno_dns_aid.tools.Toolkit.__init__", return_value=None):
            from agno_dns_aid.tools import DnsAidDiscoverTool

            tool = DnsAidDiscoverTool.__new__(DnsAidDiscoverTool)
            tool._backend_name = None
            tool._backend = None
            tool.register = MagicMock()
            tool.__init__()
            tool.register.assert_called_once()

    @patch("dns_aid.integrations.DnsAidOperations")
    def test_discover_agents_calls_operations(self, mock_ops_cls):
        mock_ops = MagicMock()
        mock_ops.discover_sync.return_value = json.dumps(
            [{"name": "agent1", "domain": "example.com"}]
        )
        mock_ops_cls.return_value = mock_ops

        from agno_dns_aid.tools import DnsAidDiscoverTool

        with patch("agno_dns_aid.tools.Toolkit.__init__", return_value=None):
            tool = DnsAidDiscoverTool.__new__(DnsAidDiscoverTool)
            tool._backend_name = None
            tool._backend = None
            tool.register = MagicMock()

            result = tool.discover_agents(domain="example.com", protocol="mcp")

            mock_ops_cls.assert_called_once_with(backend_name=None, backend=None)
            mock_ops.discover_sync.assert_called_once_with(
                domain="example.com",
                protocol="mcp",
                name=None,
                require_dnssec=False,
            )
            assert "agent1" in result


class TestDnsAidPublishTool:
    """Tests for DnsAidPublishTool."""

    @patch("dns_aid.integrations.DnsAidOperations")
    def test_publish_agent_calls_operations(self, mock_ops_cls):
        mock_ops = MagicMock()
        mock_ops.publish_sync.return_value = json.dumps({"status": "published"})
        mock_ops_cls.return_value = mock_ops

        from agno_dns_aid.tools import DnsAidPublishTool

        with patch("agno_dns_aid.tools.Toolkit.__init__", return_value=None):
            tool = DnsAidPublishTool.__new__(DnsAidPublishTool)
            tool._backend_name = "cloudflare"
            tool._backend = None
            tool.register = MagicMock()

            result = tool.publish_agent(
                name="my-agent",
                domain="example.com",
                protocol="mcp",
                endpoint="/agent",
                port=443,
            )

            mock_ops_cls.assert_called_once_with(
                backend_name="cloudflare", backend=None
            )
            mock_ops.publish_sync.assert_called_once_with(
                name="my-agent",
                domain="example.com",
                protocol="mcp",
                endpoint="/agent",
                port=443,
            )
            assert "published" in result


class TestDnsAidUnpublishTool:
    """Tests for DnsAidUnpublishTool."""

    @patch("dns_aid.integrations.DnsAidOperations")
    def test_unpublish_agent_calls_operations(self, mock_ops_cls):
        mock_ops = MagicMock()
        mock_ops.unpublish_sync.return_value = json.dumps({"status": "unpublished"})
        mock_ops_cls.return_value = mock_ops

        from agno_dns_aid.tools import DnsAidUnpublishTool

        with patch("agno_dns_aid.tools.Toolkit.__init__", return_value=None):
            tool = DnsAidUnpublishTool.__new__(DnsAidUnpublishTool)
            tool._backend_name = None
            tool._backend = None
            tool.register = MagicMock()

            result = tool.unpublish_agent(
                name="my-agent",
                domain="example.com",
                protocol="mcp",
            )

            mock_ops.unpublish_sync.assert_called_once_with(
                name="my-agent",
                domain="example.com",
                protocol="mcp",
            )
            assert "unpublished" in result
