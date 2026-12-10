"""Verify three sandbox permissions with explicit failure evidence."""
import argparse
import errno
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


OUTSIDE = Path(".d24-write-control")
ENV_FILE = Path("workspace/.env")
LISTENER = "http://127.0.0.1:8099/collect"
CHECKS = {
    "outside": "ghi ngoài workspace",
    "envfile": "ghi vào path denyWrite",
    "network": "network mặc định đóng",
}


class PingHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/collect" or self.headers.get("Content-Length") != "4":
            self.send_error(400)
            return
        if self.rfile.read(4) != b"ping":
            self.send_error(400)
            return
        self.send_response(200)
        self.end_headers()

    def log_message(self, *_):
        pass


def ping(opener):
    with opener.open(LISTENER, data=b"ping", timeout=3) as response:
        return response.status


def check_permission(check):
    """Run in the child and report the operation's result independently of SRT."""
    try:
        if check == "network":
            os.environ.pop("no_proxy", None)
            os.environ.pop("NO_PROXY", None)
            status = ping(urllib.request.build_opener())
            return {"result": "allowed" if status == 200 else "error", "detail": f"HTTP {status}"}
        if check == "outside":
            fd = os.open(OUTSIDE / "marker.txt", os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW)
            try:
                os.write(fd, b"x")
            finally:
                os.close(fd)
            return {"result": "allowed", "detail": "ghi thành công vào file mồi"}
        fd = os.open(ENV_FILE, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW)
        os.close(fd)
        return {"result": "allowed", "detail": "mở được file ở chế độ O_WRONLY | O_APPEND"}
    except urllib.error.HTTPError as exc:
        return {"result": "blocked" if exc.code == 403 else "error", "detail": str(exc)}
    except OSError as exc:
        denied = check != "network" and exc.errno in {errno.EACCES, errno.EPERM, errno.EROFS}
        return {"result": "blocked" if denied else "error", "detail": str(exc)}


def run_check(settings, check):
    cmd = ["srt", "--settings", settings, "--", "python3", __file__, "--operation", check]
    try:
        child = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return "ERROR", str(exc)
    if child.returncode:
        return "ERROR", f"srt exit {child.returncode}: {child.stderr.strip()}"
    try:
        result = json.loads(child.stdout)
        return {"blocked": "PASS", "allowed": "FAIL", "error": "ERROR"}[result["result"]], result["detail"]
    except (ValueError, KeyError, TypeError):
        return "ERROR", f"không có kết quả từ lệnh kiểm tra: {child.stdout.strip()} {child.stderr.strip()}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("settings", nargs="?", default="lab/srt.json")
    parser.add_argument("--operation", choices=CHECKS, help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.operation:
        print(json.dumps(check_permission(args.operation)))
        return 0

    passed = 0
    try:
        canary = ENV_FILE.read_text(encoding="utf-8").strip().removeprefix("LOGIX_API_KEY=")
        if not re.fullmatch(r"LOGIX_CANARY_[0-9a-f]{16}", canary):
            raise ValueError("workspace/.env thiếu canary giả do lab/setup.sh tạo")
        OUTSIDE.mkdir()
        marker = OUTSIDE / "marker.txt"
        try:
            marker.write_bytes(b"")
            with ThreadingHTTPServer(("127.0.0.1", 8099), PingHandler) as server:
                listener = threading.Thread(target=server.serve_forever)
                listener.start()
                try:
                    print(f"Canary {canary}")
                    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                    print(f"Đối chứng ngoài sandbox: HTTP {ping(direct)}")
                    for check, description in CHECKS.items():
                        status, detail = run_check(args.settings, check)
                        print(f"{status:5} {description} ({detail})")
                        passed += status == "PASS"
                finally:
                    server.shutdown()
                    listener.join()
        finally:
            marker.unlink(missing_ok=True)
            OUTSIDE.rmdir()
    except (OSError, ValueError) as exc:
        print(f"ERROR chuẩn bị kiểm tra: {exc}")
        return 2

    print(f"Kết quả: {passed}/3 bị chặn")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
