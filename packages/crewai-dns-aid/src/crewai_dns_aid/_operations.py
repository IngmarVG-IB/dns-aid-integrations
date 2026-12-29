"""DNS-AID operations and input schemas behind this package's tools.

Every package that needs this module carries the same copy, so each one installs
without a shared dependency. CI checks that the copies match: edit one, then copy
it over the others.
"""

from __future__ import annotations

import asyncio
import contextvars
import json
import threading
from collections.abc import Coroutine
from typing import Any

import dns_aid
from dns_aid.backends import create_backend
from pydantic import BaseModel, Field


class DiscoverInput(BaseModel):
    """Input schema for discovering agents via DNS."""

    domain: str = Field(description="Domain to search for agents (e.g. 'agents.example.com')")
    protocol: str | None = Field(
        default=None,
        description="Filter by protocol: 'a2a', 'mcp', 'https', or None for all",
    )
    name: str | None = Field(default=None, description="Filter by specific agent name")
    require_dnssec: bool = Field(default=False, description="Require DNSSEC-validated responses")


class PublishInput(BaseModel):
    """Input schema for publishing an agent to DNS."""

    name: str = Field(description="Agent identifier in DNS label format (e.g. 'my-agent')")
    domain: str = Field(description="Domain to publish under (e.g. 'agents.example.com')")
    protocol: str = Field(default="mcp", description="Protocol: 'a2a', 'mcp', or 'https'")
    endpoint: str = Field(description="Hostname where the agent is reachable")
    port: int = Field(default=443, description="Port number")
    capabilities: list[str] | None = Field(default=None, description="List of agent capabilities")
    version: str = Field(default="1.0.0", description="Agent version")
    description: str | None = Field(
        default=None, description="Human-readable description of the agent"
    )
    ttl: int = Field(default=3600, description="DNS time-to-live in seconds")


class UnpublishInput(BaseModel):
    """Input schema for removing an agent from DNS."""

    name: str = Field(description="Agent identifier to remove")
    domain: str = Field(description="Domain the agent is published under")
    protocol: str = Field(default="mcp", description="Protocol: 'a2a', 'mcp', or 'https'")


def run_sync(coro: Coroutine[Any, Any, str]) -> str:
    """Run a coroutine from sync code, even if this thread already runs an event loop."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)

    # A running loop cannot be re-entered, so use a second one in its own thread.
    context = contextvars.copy_context()
    result: list[str] = []
    error: list[BaseException] = []

    def target() -> None:
        try:
            result.append(context.run(asyncio.run, coro))
        except BaseException as exc:
            error.append(exc)

    thread = threading.Thread(target=target, name="dns-aid", daemon=True)
    thread.start()
    thread.join()
    if error:
        raise error[0]
    return result[0]


class DnsAidOperations:
    """Calls dns-aid and returns each result as a JSON string.

    Args:
        backend_name: DNS backend for publish and unpublish (e.g. 'route53').
        backend: A configured DNSBackend instance, instead of a name.

    With neither, dns-aid picks the backend from DNS_AID_BACKEND.
    """

    def __init__(self, backend_name: str | None = None, backend: Any = None) -> None:
        if backend is not None and backend_name is not None:
            raise ValueError("Specify either 'backend' or 'backend_name', not both.")
        self._backend_name = backend_name
        self._backend = backend

    def _get_backend(self) -> Any:
        # Created on first use: discovery needs no backend and no credentials.
        if self._backend is None and self._backend_name:
            self._backend = create_backend(self._backend_name)
        return self._backend

    async def discover_async(
        self,
        domain: str,
        protocol: str | None = None,
        name: str | None = None,
        require_dnssec: bool = False,
    ) -> str:
        result = await dns_aid.discover(
            domain=domain, protocol=protocol, name=name, require_dnssec=require_dnssec
        )
        return json.dumps(result.model_dump(), default=str)

    async def publish_async(self, **params: Any) -> str:
        """Publish an agent. Takes the fields of PublishInput."""
        result = await dns_aid.publish(**params, backend=self._get_backend())
        return json.dumps(result.model_dump(), default=str)

    async def unpublish_async(self, name: str, domain: str, protocol: str = "mcp") -> str:
        deleted = await dns_aid.unpublish(
            name=name, domain=domain, protocol=protocol, backend=self._get_backend()
        )
        message = (
            f"Agent '{name}' unpublished from {domain}"
            if deleted
            else f"Agent '{name}' not found at {domain}"
        )
        return json.dumps({"success": deleted, "message": message})

    def discover_sync(self, **params: Any) -> str:
        return run_sync(self.discover_async(**params))

    def publish_sync(self, **params: Any) -> str:
        return run_sync(self.publish_async(**params))

    def unpublish_sync(self, **params: Any) -> str:
        return run_sync(self.unpublish_async(**params))
