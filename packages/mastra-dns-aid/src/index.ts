/**
 * DNS-AID integration for Mastra.
 *
 * Runs the dns-aid MCP server as a child process and exposes DNS-based agent
 * discovery as Mastra tools.
 *
 * Requires Python and dns-aid with its MCP extra: pip install "dns-aid[mcp]"
 */

import { createTool } from "@mastra/core/tools";
import { Client } from "@modelcontextprotocol/client";
import { StdioClientTransport } from "@modelcontextprotocol/client/stdio";
import { z } from "zod";

const TIMEOUT_MS = 30_000;

const protocolSchema = z.enum(["mcp", "a2a"]);

/** Protocols the dns-aid MCP server accepts. */
export type Protocol = z.infer<typeof protocolSchema>;

export interface DnsAidConfig {
  /** Path to Python executable. Defaults to "python". */
  pythonPath?: string;
  /**
   * DNS backend for publishing and unpublishing, e.g. "cloudflare".
   * Defaults to DNS_AID_BACKEND, then to the dns-aid server's own default.
   */
  backend?: string;
}

/**
 * DNS-AID integration for Mastra.
 *
 * The first call starts the dns-aid server and later calls reuse it. Call
 * close() when you are done, or the server keeps the Node.js process alive.
 *
 * @example
 * ```ts
 * const dnsAid = new DnsAidIntegration();
 * const agent = new Agent({ ..., tools: dnsAid.getTools() });
 * const result = await dnsAid.discoverAgents("agents.example.com");
 * await dnsAid.close();
 * ```
 */
export class DnsAidIntegration {
  private readonly pythonPath: string;
  private readonly backend: string | undefined;
  private client: Promise<Client> | undefined;

  constructor(config: DnsAidConfig = {}) {
    this.pythonPath = config.pythonPath ?? "python";
    this.backend = config.backend ?? (process.env.DNS_AID_BACKEND || undefined);
  }

  /**
   * Discover agents at a domain via DNS-AID.
   */
  async discoverAgents(domain: string, protocol?: Protocol): Promise<unknown> {
    return this.callMcpTool("discover_agents_via_dns", { domain, protocol });
  }

  /**
   * Publish an agent to DNS via DNS-AID.
   */
  async publishAgent(params: {
    name: string;
    domain: string;
    protocol?: Protocol;
    endpoint: string;
    port?: number;
    capabilities?: string[];
  }): Promise<unknown> {
    return this.callMcpTool("publish_agent_to_dns", { ...params, backend: this.backend });
  }

  /**
   * Remove an agent from DNS via DNS-AID.
   */
  async unpublishAgent(
    name: string,
    domain: string,
    protocol: Protocol = "mcp"
  ): Promise<unknown> {
    return this.callMcpTool("delete_agent_from_dns", {
      name,
      domain,
      protocol,
      backend: this.backend,
    });
  }

  /**
   * Get the Mastra tools to pass to an Agent.
   */
  getTools() {
    return {
      discover_agents: createTool({
        id: "discover_agents",
        description: "Query DNS SVCB records to find AI agents at a domain",
        inputSchema: z.object({
          domain: z.string().describe("Domain to search"),
          protocol: protocolSchema.optional().describe("Filter by protocol"),
        }),
        execute: async ({ domain, protocol }) => this.discoverAgents(domain, protocol),
      }),
      publish_agent: createTool({
        id: "publish_agent",
        description: "Create DNS-AID records for an AI agent",
        inputSchema: z.object({
          name: z.string().describe("Agent identifier in DNS label format"),
          domain: z.string().describe("Domain to publish under"),
          protocol: protocolSchema.default("mcp"),
          endpoint: z.string().describe("Hostname where the agent is reachable"),
        }),
        execute: async (params) => this.publishAgent(params),
      }),
    };
  }

  /**
   * Stop the dns-aid server. A later call starts it again.
   */
  async close(): Promise<void> {
    const client = this.client;
    this.client = undefined;
    // A server that never started has nothing to stop.
    await client?.then((c) => c.close(), () => undefined);
  }

  private async callMcpTool(
    name: string,
    params: Record<string, unknown>
  ): Promise<unknown> {
    const client = await this.connect();
    const result = await client.callTool(
      { name, arguments: params },
      { timeout: TIMEOUT_MS }
    );
    const text = result.content
      .map((item) => (item.type === "text" ? item.text : ""))
      .join("");
    if (result.isError) {
      throw new Error(`dns-aid ${name} failed: ${text}`);
    }
    return JSON.parse(text);
  }

  private connect(): Promise<Client> {
    if (!this.client) {
      const starting: Promise<Client> = this.start(() => {
        // Start a new server next time if this one exits or never starts.
        if (this.client === starting) this.client = undefined;
      });
      this.client = starting;
    }
    return this.client;
  }

  private async start(onClosed: () => void): Promise<Client> {
    const transport = new StdioClientTransport({
      command: this.pythonPath,
      args: ["-c", "from dns_aid.mcp.server import main; main()"],
      // By default the child gets almost no environment, but dns-aid reads
      // its backend settings and credentials from it.
      env: Object.fromEntries(
        Object.entries(process.env).filter(
          (entry): entry is [string, string] => entry[1] !== undefined
        )
      ),
      stderr: "pipe",
    });
    // Keep the end of the server's log to explain a failed start.
    let log = "";
    transport.stderr?.on("data", (chunk: Buffer) => {
      log = (log + chunk.toString()).slice(-2000);
    });

    const client = new Client({ name: "@dns-aid/mastra", version: "0.1.0" });
    client.onclose = onClosed;
    try {
      await client.connect(transport, { timeout: TIMEOUT_MS });
    } catch (error) {
      onClosed();
      await client.close();
      throw new Error(
        `Failed to start the dns-aid MCP server with "${this.pythonPath}". ` +
          `Install it with: pip install "dns-aid[mcp]"\n${log}`,
        { cause: error }
      );
    }
    return client;
  }
}

export default DnsAidIntegration;
