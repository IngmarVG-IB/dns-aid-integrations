"""DNS-AID tools for OpenAI Agents SDK."""

from openai_agents_dns_aid.handoff_resolver import DnsAidHandoffResolver
from openai_agents_dns_aid.tools import (
    discover_agents,
    publish_agent,
    unpublish_agent,
)

__all__ = [
    "discover_agents",
    "publish_agent",
    "unpublish_agent",
    "DnsAidHandoffResolver",
]
