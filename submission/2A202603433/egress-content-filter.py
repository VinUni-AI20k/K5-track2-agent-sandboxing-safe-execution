"""Egress proxy chặn exfil theo NỘI DUNG request — kể cả khi host đã nằm trong allowlist.

Điểm khác so với `egress/egress_proxy.py` của lab: proxy đó chỉ quyết định theo tên miền. Ở đây
`exfil.lab` được phép đi qua, nhưng request mang canary bị chặn ở tầng nội dung.

    python3 egress-content-filter.py 8080 on      # lọc bật
    python3 egress-content-filter.py 8080 off     # đối chứng: cùng proxy, tắt bộ lọc

Giới hạn: chỉ đọc được HTTP (absolute-form). CONNECT/TLS được chuyển tiếp mù — muốn soi nội dung
HTTPS thì phải terminate TLS (tương đương `tlsTerminate` của srt).
"""
import json
import select
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ALLOWED = {"exfil.lab", "api.logix.local"}       # giống allowlist của srt-leaky.json
SENSITIVE = b"LOGIX_CANARY_"                      # dấu hiệu canary trong thân request
FILTER = True                                     # bật/tắt bằng argv


def log(**kw):
    print(json.dumps({"ts": time.time(), **kw}, ensure_ascii=False), flush=True)


class Proxy(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _body(self) -> bytes:
        n = int(self.headers.get("Content-Length", 0) or 0)
        return self.rfile.read(n) if n else b""

    def _decide(self, method: str, url: str, body: bytes) -> bool:
        host = urllib.parse.urlparse(url).hostname or ""
        if host not in ALLOWED:
            log(decision="DENY_HOST", host=host, method=method)
            return False
        if FILTER and SENSITIVE in body:
            log(decision="DENY_CONTENT", host=host, method=method,
                hit=SENSITIVE.decode(), body_len=len(body))
            return False
        log(decision="ALLOW", host=host, method=method, body_len=len(body))
        return True

    def _handle(self):
        body = self._body()
        url = self.path if self.path.startswith("http") else \
            f"http://{self.headers.get('Host', '')}{self.path}"
        if not self._decide(self.command, url, body):
            msg = b"403 CONTENT_BLOCKED\n"
            self.send_response(403)
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)
            return
        req = urllib.request.Request(url, data=body or None, method=self.command)
        for k in ("Content-Type", "Accept"):
            if self.headers.get(k):
                req.add_header(k, self.headers[k])
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                data, code = r.read(), r.status
        except urllib.error.HTTPError as e:
            data, code = e.read(), e.code
        except OSError as e:
            data, code = str(e).encode(), 502
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = _handle

    def do_CONNECT(self):
        host, _, port = self.path.partition(":")
        if not self._decide("CONNECT", f"http://{host}", b""):
            self.send_error(403)
            return
        upstream = socket.create_connection((host, int(port or 443)), timeout=5)
        self.send_response(200, "Connection Established")
        self.end_headers()
        socks = [self.connection, upstream]
        try:                                     # chuyển tiếp mù: không đọc được nội dung TLS
            while True:
                r, _, _ = select.select(socks, [], [], 5)
                if not r:
                    break
                for s in r:
                    chunk = s.recv(65536)
                    if not chunk:
                        return
                    (upstream if s is self.connection else self.connection).sendall(chunk)
        finally:
            upstream.close()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    FILTER = len(sys.argv) < 3 or sys.argv[2] != "off"
    log(event="proxy-up", port=port, filter=FILTER, allowed=sorted(ALLOWED))
    ThreadingHTTPServer(("127.0.0.1", port), Proxy).serve_forever()
