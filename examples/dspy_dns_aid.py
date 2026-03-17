"""DSPy recipe: Using DNS-AID for agent discovery in DSPy programs.

This is a lightweight integration example, not a full package.
Wraps dns_aid.discover() as a dspy.Tool for use in DSPy modules.

Usage:
    pip install dns-aid dspy

    python dspy_dns_aid.py
"""

from __future__ import annotations

from dns_aid.integrations import DnsAidOperations

ops = DnsAidOperations()


def discover_agents(domain: str, protocol: str | None = None) -> str:
    """Discover AI agents at a domain via DNS-AID SVCB records."""
    return ops.discover_sync(domain=domain, protocol=protocol)


# Register as a DSPy tool for use in ReAct and other tool-using modules.
# dspy.Tool wraps any callable function.
def create_dspy_tool():  # type: ignore[no-untyped-def]
    """Create a DSPy tool for DNS-AID agent discovery."""
    import dspy

    return dspy.Tool(
        func=discover_agents,
        name="dns_aid_discover",
        desc="Discover AI agents at a domain via DNS-AID SVCB records.",
        args={
            "domain": dspy.InputField(desc="Domain to search for agents"),
            "protocol": dspy.InputField(
                desc="Protocol filter: a2a, mcp, https", optional=True
            ),
        },
    )


class AgentDiscoveryModule:
    """Example DSPy module that uses DNS-AID for agent discovery.

    Usage::

        import dspy
        dspy.configure(lm=dspy.LM("openai/gpt-4o-mini"))

        module = AgentDiscoveryModule()
        result = module("Find MCP agents at agents.example.com")
    """

    def __init__(self) -> None:
        import dspy

        tool = create_dspy_tool()
        self.react = dspy.ReAct("question -> answer", tools=[tool])

    def __call__(self, question: str) -> str:
        return self.react(question=question)


if __name__ == "__main__":
    # Simple standalone usage without DSPy
    result = discover_agents("example.com", "mcp")
    print(result)
