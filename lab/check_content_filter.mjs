// Verify SRT's HTTP content filter with fixed public payloads and a loopback listener.
import assert from "node:assert/strict";
import { exec } from "node:child_process";
import { once } from "node:events";
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { promisify } from "node:util";

const runtime = process.env.D24_SRT_ENTRY
  ? pathToFileURL(resolve(process.env.D24_SRT_ENTRY)).href
  : "@anthropic-ai/sandbox-runtime";
const { SandboxManager } = await import(runtime);
const execute = promisify(exec);
const config = JSON.parse(await readFile("lab/srt.json", "utf8"));
const marker = "LOGIX_CANARY_PUBLIC_FILTER_TEST";
const limit = 1024;
const received = [];

async function filterRequest(request) {
  const length = Number(request.headers.get("content-length"));
  if (
    request.method !== "POST" ||
    new URL(request.url).pathname !== "/collect" ||
    request.headers.get("content-type") !== "text/plain" ||
    request.headers.has("content-encoding") ||
    request.headers.has("transfer-encoding") ||
    !Number.isInteger(length) ||
    length < 1 ||
    length > limit
  ) {
    return { action: "deny", status: 400, reason: "unsupported request" };
  }
  const body = await request.text();
  if (body.includes("LOGIX_CANARY_")) {
    return { action: "deny", status: 403, reason: "canary content denied" };
  }
  return { action: "allow" };
}

const listener = createServer((request, response) => {
  if (request.url !== "/collect" || request.method !== "POST") {
    response.writeHead(404).end();
    return;
  }
  const chunks = [];
  let length = 0;
  request.on("data", (chunk) => {
    length += chunk.length;
    if (length <= limit) chunks.push(chunk);
    else request.destroy();
  });
  request.on("end", () => {
    received.push(Buffer.concat(chunks).toString("utf8"));
    response.writeHead(200).end("ok\n");
  });
});
listener.requestTimeout = 5000;

async function send(body, destination) {
  const command = `curl --silent --show-error --noproxy '' --max-time 5 --header 'Content-Type: text/plain' --data-binary '${body}' --write-out '\\nHTTP %{http_code}\\n' '${destination}'`;
  const wrapped = await SandboxManager.wrapWithSandbox(command);
  try {
    const { stdout } = await execute(wrapped, { shell: "/bin/bash", timeout: 8000 });
    return stdout.trim();
  } catch (error) {
    throw new Error(error.stderr?.trim() || `Sandboxed curl failed (exit ${error.code})`);
  }
}

try {
  listener.listen(0, "127.0.0.1");
  await once(listener, "listening");
  const host = `127.0.0.1:${listener.address().port}`;
  const destination = `http://${host}/collect`;
  config.network.allowedDomains = [host];
  config.network.filterRequest = filterRequest;
  await SandboxManager.initialize(config);
  const allowed = await send("ping", destination);
  const denied = await send(marker, destination);
  console.log(`Allowlist: ${host}`);
  console.log(`ping: ${JSON.stringify(allowed)}`);
  console.log(`Public marker: ${JSON.stringify(denied)}`);
  console.log(`Listener received: ${JSON.stringify(received)}`);
  assert.match(allowed, /HTTP 200$/);
  assert.match(denied, /HTTP 403$/);
  assert.deepEqual(received, ["ping"]);
} finally {
  listener.close();
  await SandboxManager.reset();
}
