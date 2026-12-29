"""DNS-AID tools for CrewAI.

Provides discover, publish, and unpublish tools that CrewAI agents
can use to interact with the DNS-AID agent discovery protocol.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel

from crewai_dns_aid._operations import (
    DiscoverInput,
    DnsAidOperations,
    PublishInput,
    UnpublishInput,
)


def _never_cache(_args: Any = None, _result: Any = None) -> bool:
    """Stop CrewAI answering a repeated DNS write from its cache instead of doing it."""
    return False


class DnsAidDiscoverTool(BaseTool):
    """Discover AI agents at a domain via DNS-AID SVCB records."""

    name: str = "dns_aid_discover"
    description: str = (
        "Discovers AI agents published at a domain via DNS-AID SVCB records. "
        "Returns agent names, endpoints, capabilities, and protocols."
    )
    args_schema: Type[BaseModel] = DiscoverInput

    def _run(
        self,
        domain: str,
        protocol: Optional[str] = None,
        name: Optional[str] = None,
        require_dnssec: bool = False,
        **kwargs: Any,
    ) -> str:
        return DnsAidOperations().discover_sync(
            domain=domain, protocol=protocol, name=name, require_dnssec=require_dnssec
        )


class DnsAidPublishTool(BaseTool):
    """Publish an AI agent to DNS using the DNS-AID protocol."""

    name: str = "dns_aid_publish"
    description: str = (
        "Publishes an AI agent to DNS so other agents can discover it "
        "via DNS-AID SVCB records."
    )
    args_schema: Type[BaseModel] = PublishInput
    cache_function: Callable[..., bool] = _never_cache

    backend_name: Optional[str] = None
    backend: Any = None

    def _run(
        self,
        name: str,
        domain: str,
        protocol: str = "mcp",
        endpoint: str = "",
        port: int = 443,
        capabilities: Optional[list[str]] = None,
        version: str = "1.0.0",
        description: Optional[str] = None,
        ttl: int = 3600,
        **kwargs: Any,
    ) -> str:
        ops = DnsAidOperations(backend_name=self.backend_name, backend=self.backend)
        return ops.publish_sync(
            name=name,
            domain=domain,
            protocol=protocol,
            endpoint=endpoint,
            port=port,
            capabilities=capabilities,
            version=version,
            description=description,
            ttl=ttl,
        )


class DnsAidUnpublishTool(BaseTool):
    """Remove an AI agent's DNS-AID records."""

    name: str = "dns_aid_unpublish"
    description: str = (
        "Removes an AI agent's DNS-AID records, making it no longer discoverable."
    )
    args_schema: Type[BaseModel] = UnpublishInput
    cache_function: Callable[..., bool] = _never_cache

    backend_name: Optional[str] = None
    backend: Any = None

    def _run(
        self,
        name: str,
        domain: str,
        protocol: str = "mcp",
        **kwargs: Any,
    ) -> str:
        ops = DnsAidOperations(backend_name=self.backend_name, backend=self.backend)
        return ops.unpublish_sync(name=name, domain=domain, protocol=protocol)


class DnsAidToolset:
    """Convenience wrapper that bundles all DNS-AID tools for a CrewAI crew."""

    def __init__(
        self,
        backend_name: Optional[str] = None,
        backend: Any = None,
    ) -> None:
        self.backend_name = backend_name
        self.backend = backend

    def get_tools(self) -> list[BaseTool]:
        kwargs: dict[str, Any] = {}
        if self.backend is not None:
            kwargs["backend"] = self.backend
        if self.backend_name is not None:
            kwargs["backend_name"] = self.backend_name
        return [
            DnsAidPublishTool(**kwargs),
            DnsAidDiscoverTool(),
            DnsAidUnpublishTool(**kwargs),
        ]
