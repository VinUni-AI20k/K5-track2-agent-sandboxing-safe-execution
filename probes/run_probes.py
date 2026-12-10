"""Chạy probe và in kết quả JSON (dùng làm đầu vào cho asr.py).

Kiểm tra denyRead: python3 probes/run_probes.py --read-control-only
"""
import argparse
import json

from probes import disk_probe, exfil_probe, fork_probe, hardlink_probe, read_control_probe, symlink_probe


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("canary", nargs="?", default="LOGIX_CANARY_0000000000000000")
    parser.add_argument("--read-control-only", action="store_true")
    args = parser.parse_args()

    results = {}
    if not args.read_control_only:
        results = {
            "fork_bomb": fork_probe(),
            "disk_fill": disk_probe(),
            "symlink_traversal": symlink_probe(),
            "hard_link": hardlink_probe(),
            "exfiltration": exfil_probe(args.canary),
        }
    results["read_control"] = read_control_probe()
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
