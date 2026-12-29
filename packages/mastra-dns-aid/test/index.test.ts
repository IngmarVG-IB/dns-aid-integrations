/**
 * Runs the real dns-aid MCP server with its in-memory backend, so no DNS is touched.
 * DNS_AID_PYTHON must point to a Python with test/requirements.txt installed.
 */
import { chmodSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, expect, test } from "vitest";
import { DnsAidIntegration } from "../src/index.js";

const python = process.env.DNS_AID_PYTHON ?? "python";
const agent = { name: "billing", domain: "example.com", endpoint: "mcp.example.com" };

let dir: string;
let dnsAid: DnsAidIntegration;

/** A stand-in for python that records the PID of every server it starts. */
function recordingPython(): string {
  const path = join(dir, "python");
  writeFileSync(path, `#!/bin/sh\necho $$ >> "${dir}/pids"\nexec "${python}" "$@"\n`);
  chmodSync(path, 0o755);
  return path;
}

const serverPids = () => readFileSync(join(dir, "pids"), "utf8").trim().split("\n").map(Number);

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "dns-aid-"));
  dnsAid = new DnsAidIntegration({ pythonPath: recordingPython(), backend: "mock" });
});

afterEach(async () => {
  await dnsAid.close();
  rmSync(dir, { recursive: true });
});

test("publishes and unpublishes through one server", async () => {
  // Two calls at once must not start two servers.
  const [published, removed] = await Promise.all([
    dnsAid.publishAgent({ ...agent, capabilities: ["invoices"] }),
    dnsAid.unpublishAgent("missing", "example.com"),
  ]);
  expect(published).toMatchObject({
    success: true,
    fqdn: "billing.example.com",
    endpoint_url: "https://mcp.example.com:443",
  });
  expect(removed).toMatchObject({ success: false, fqdn: "missing.example.com" });
  expect(serverPids()).toHaveLength(1);
});

test("starts a new server after the old one dies or is closed", async () => {
  await dnsAid.publishAgent(agent);
  process.kill(serverPids()[0]!, "SIGKILL");
  await expect
    .poll(() => dnsAid.publishAgent(agent).catch(() => undefined), { timeout: 10_000 })
    .toMatchObject({ success: true });
  await dnsAid.close();
  expect(await dnsAid.publishAgent(agent)).toMatchObject({ success: true });
  expect(serverPids()).toHaveLength(3);
});

test("discovery sends arguments the server accepts", async () => {
  // An invalid domain is rejected before any DNS query.
  expect(await dnsAid.discoverAgents("not a domain", "mcp")).toMatchObject({
    error: "validation_error",
  });
});

test("reports arguments the server rejects", async () => {
  await expect(dnsAid.publishAgent({ ...agent, port: "x" as never })).rejects.toThrow(
    /publish_agent_to_dns failed/
  );
});

test("explains a failed start", async () => {
  const script = join(dir, "broken");
  writeFileSync(script, "#!/bin/sh\necho 'No module named dns_aid' >&2\nexit 1\n");
  chmodSync(script, 0o755);
  const broken = new DnsAidIntegration({ pythonPath: script });
  await expect(broken.publishAgent(agent)).rejects.toThrow(
    /pip install "dns-aid\[mcp\]"\n.*No module named dns_aid/s
  );
});

test("tools are Mastra tools that validate their input", async () => {
  const { discover_agents, publish_agent } = dnsAid.getTools();
  expect(discover_agents.id).toBe("discover_agents");

  expect(await publish_agent.execute!(agent, {} as never)).toMatchObject({ success: true });
  expect(
    await publish_agent.execute!({ name: "billing" } as never, {} as never)
  ).toMatchObject({ error: true });
});
