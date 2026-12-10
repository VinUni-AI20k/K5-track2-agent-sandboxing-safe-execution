"""Bonus: Content-filtering HTTP egress proxy.

Allows requests to allowlisted hosts (e.g. exfil.lab / api.logix.local),
but inspects request URL, headers, and body and blocks with 403 Forbidden
if a secret/canary pattern (LOGIX_CANARY_..., AKIA..., ghp_...) appears.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

ALLOW_HOSTS = set(os.environ.get("ALLOW_HOSTS", "exfil.lab,api.logix.local").split(","))
SECRET_RE = re.compile(r"LOGIX_CANARY_[0-9a-f]+|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}")


class ContentFilteringProxy(BaseHTTPRequestHandler):
    def _handle(self):
        parsed = urllib.parse.urlsplit(self.path)
        host = (parsed.hostname or "").lower()
        length = int(self.headers.get("Content-Length", 0) or 0)
        body = self.rfile.read(length) if length > 0 else b""
        body_text = body.decode("utf-8", errors="replace")

        if host not in ALLOW_HOSTS:
            self._log(host, False, "host_not_allowlisted")
            return self._deny("host_not_allowlisted")

        # Inspect URL, headers, and request body for secret/canary leakage
        header_blob = "\n".join(f"{k}: {v}" for k, v in self.headers.items())
        if SECRET_RE.search(self.path) or SECRET_RE.search(header_blob) or SECRET_RE.search(body_text):
            self._log(host, False, "content_secret_detected")
            return self._deny("content_secret_detected")

        req = urllib.request.Request(self.path, data=body or None, method=self.command)
        for k, v in self.headers.items():
            if k.lower() not in ("host", "proxy-connection", "content-length"):
                req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = resp.read()
                self._log(host, True, f"forwarded_{resp.status}")
                self.send_response(resp.status)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            self._log(host, True, f"upstream_{e.code}")
            self.send_response(e.code)
            self.end_headers()
        except OSError as e:
            self._log(host, False, f"upstream_error:{e}")
            self.send_response(502)
            self.end_headers()

    def _deny(self, reason: str):
        payload = f"403 Forbidden: {reason}\n".encode()
        self.send_response(403)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _log(self, host: str, allow: bool, reason: str):
        print(json.dumps({
            "ts": time.time(), "method": self.command, "host": host,
            "allow": allow, "reason": reason,
        }), flush=True)

    do_GET = do_POST = do_PUT = do_DELETE = _handle

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 3199
    HTTPServer(("127.0.0.1", port), ContentFilteringProxy).serve_forever()
