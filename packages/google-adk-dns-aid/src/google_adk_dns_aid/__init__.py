"""DNS-AID tools for Google ADK with A2A Agent Card bridge."""

from google_adk_dns_aid.a2a_bridge import a2a_agent_from_record
from google_adk_dns_aid.tools import (
    discover_agents,
    get_dns_aid_tools,
    publish_agent,
    unpublish_agent,
)

__all__ = [
    "discover_agents",
    "publish_agent",
    "unpublish_agent",
    "get_dns_aid_tools",
    "a2a_agent_from_record",
]
