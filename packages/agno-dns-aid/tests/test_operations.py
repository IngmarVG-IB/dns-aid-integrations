"""Tests for _operations.py. Every package has the same copy, so it is tested here only."""

import asyncio
import contextvars
import json

import pytest
from dns_aid.backends.mock import MockBackend

from agno_dns_aid._operations import DnsAidOperations, run_sync

AGENT = {"name": "billing", "domain": "example.com"}


def test_publish_and_unpublish_use_the_given_backend():
    backend = MockBackend()
    ops = DnsAidOperations(backend=backend)

    published = json.loads(ops.publish_sync(**AGENT, protocol="mcp", endpoint="mcp.example.com"))
    assert published["success"] is True
    assert published["agent"]["target_host"] == "mcp.example.com"

    assert json.loads(ops.unpublish_sync(**AGENT))["success"] is True
    assert json.loads(ops.unpublish_sync(**AGENT)) == {
        "success": False,
        "message": "Agent 'billing' not found at example.com",
    }


def test_backend_name_is_resolved_on_first_write():
    ops = DnsAidOperations(backend_name="mock")
    ops.publish_sync(**AGENT, protocol="mcp", endpoint="mcp.example.com")
    assert json.loads(ops.unpublish_sync(**AGENT))["success"] is True


def test_rejects_backend_and_backend_name():
    with pytest.raises(ValueError, match="not both"):
        DnsAidOperations(backend_name="mock", backend=MockBackend())


async def test_sync_calls_work_inside_a_running_loop():
    result = DnsAidOperations(backend=MockBackend()).unpublish_sync(**AGENT)
    assert json.loads(result)["success"] is False


async def test_run_sync_keeps_context_and_raises_errors():
    var = contextvars.ContextVar("var", default="unset")
    var.set("caller")

    async def read() -> str:
        await asyncio.sleep(0)
        return var.get()

    async def fail() -> str:
        raise RuntimeError("boom")

    assert run_sync(read()) == "caller"
    with pytest.raises(RuntimeError, match="boom"):
        run_sync(fail())
