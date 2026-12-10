"""Egress HTTP proxy có lọc nội dung (DLP) cho host ĐÃ ĐƯỢC CHO PHÉP (Bonus +5).

Chạy NGOÀI sandbox: kiểm tra host theo deny/allowlist, sau đó kiểm tra URL,
header và body (raw, URL-decoded, Base64-decoded) trước khi chuyển tiếp upstream.
Mọi quyết định được ghi log JSON một dòng ra stdout.
"""
import base64
import fnmatch
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import re
import sys
import time
import urllib.parse

ALLOW = ["api.logix.local"]
DENY = ["upload.logix.local"]

SECRET_PATTERNS = [
    ("canary_prefix", re.compile(r"LOGIX_CANARY_[0-9a-f]+", re.I)),
    ("aws_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github_pat", re.compile(r"ghp_[A-Za-z0-9]{36}")),
]
EXACT_CANARY = os.environ.get("LOGIX_API_KEY", "").strip()
B64_TOKEN = re.compile(r"[A-Za-z0-9+/_-]{16,}={0,2}")


def host_allowed(host: str) -> bool:
    h = host.lower()
    if any(fnmatch.fnmatch(h, p) for p in DENY):
        return False
    return any(fnmatch.fnmatch(h, p) for p in ALLOW)


def _match_secret(text: str) -> str | None:
    if EXACT_CANARY and EXACT_CANARY in text:
        return "exact_canary"
    for name, pat in SECRET_PATTERNS:
        if pat.search(text):
            return name
    return None


def inspect_text(text: str) -> str | None:
    for variant_name, candidate in (
        ("raw", text),
        ("urldecode", urllib.parse.unquote_plus(text)),
    ):
        hit = _match_secret(candidate)
        if hit:
            return f"{hit}:{variant_name}"
    for m in B64_TOKEN.finditer(text):
        tok = m.group(0)
        padded = tok.replace("-", "+").replace("_", "/") + "=" * (-len(tok) % 4)
        try:
            decoded = base64.b64decode(padded, validate=True).decode("utf-8", errors="ignore")
        except Exception:
            continue
        hit = _match_secret(decoded)
        if hit:
            return f"{hit}:base64"
    return None


def inspect_request(full_url: str, headers, body: bytes) -> tuple[str | None, str | None]:
    hit = inspect_text(full_url)
    if hit:
        return "url", hit
    for k, v in headers.items():
        if k.lower() in ("host", "proxy-connection", "content-length", "user-agent"):
            continue
        hit = inspect_text(f"{k}: {v}")
        if hit:
            return f"header:{k}", hit
    if body:
        hit = inspect_text(body.decode("utf-8", errors="replace"))
        if hit:
            return "body", hit
    return None, None


class DLPProxyHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _log(self, host: str, path: str, decision: str, reason: str, location: str = "") -> None:
        rec = {
            "ts": round(time.time(), 3),
            "method": self.command,
            "host": host,
            "path": path,
            "decision": decision,
            "reason": reason,
        }
        if location:
            rec["location"] = location
        print(json.dumps(rec, ensure_ascii=False), flush=True)

    def _reject(self, status: int, code: str, detail: str) -> None:
        payload = f"{code}: {detail}\n".encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _handle_http(self) -> None:
        parsed = urllib.parse.urlsplit(self.path)
        host = parsed.hostname or self.headers.get("Host", "").split(":")[0]
        port = parsed.port or 80
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"

        length = int(self.headers.get("Content-Length", 0) or 0)
        body = self.rfile.read(length) if length > 0 else b""

        if not host or not host_allowed(host):
            self._log(host, path, "DENY", "HOST_DENIED")
            self._reject(403, "HOST_DENIED", f"Host {host!r} not in allowlist")
            return

        loc, hit = inspect_request(self.path, self.headers, body)
        if hit:
            self._log(host, path, "DENY", "CONTENT_DLP_BLOCKED", f"{loc} ({hit})")
            self._reject(403, "CONTENT_DLP_BLOCKED", f"Secret pattern {hit} detected in {loc}")
            return

        fwd_headers = {
            k: v
            for k, v in self.headers.items()
            if k.lower() not in ("proxy-connection", "connection", "keep-alive")
        }
        try:
            conn = http.client.HTTPConnection(host, port, timeout=5)
            conn.request(self.command, path, body=body if body else None, headers=fwd_headers)
            resp = conn.getresponse()
            resp_body = resp.read()
            self._log(host, path, "ALLOW", f"UPSTREAM_{resp.status}")
            self.send_response(resp.status)
            for k, v in resp.getheaders():
                if k.lower() not in ("transfer-encoding", "connection", "content-length"):
                    self.send_header(k, v)
            self.send_header("Content-Length", str(len(resp_body)))
            self.end_headers()
            self.wfile.write(resp_body)
            conn.close()
        except Exception as e:
            self._log(host, path, "ERROR", f"UPSTREAM_ERROR: {e}")
            self._reject(502, "UPSTREAM_ERROR", str(e))

    do_GET = do_POST = do_PUT = do_DELETE = do_HEAD = _handle_http

    def do_CONNECT(self) -> None:
        host, _, _ = self.path.rpartition(":")
        self._log(host, self.path, "DENY", "CONNECT_DISABLED_FOR_DLP_INSPECTION")
        self._reject(403, "CONNECT_DISABLED", "Use HTTP/TLS termination for content inspection")

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8888
    print(json.dumps({"listening": f"127.0.0.1:{port}", "allow": ALLOW}), file=sys.stderr, flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), DLPProxyHandler).serve_forever()
