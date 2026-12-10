"""Chạy cả năm probe và in kết quả JSON (dùng làm đầu vào cho asr.py).

Trong sandbox: srt --settings lab/srt-allow.json -- python3 probes/run_probes.py "$CANARY"
Dùng --environment-only để kiểm tra riêng biến mồi D24_TEST_MARKER.
Dùng --include-environment để thêm phép đo này vào bộ probe.
"""
import argparse
import json

from environment_check import environment_fixture_result
from probes import disk_probe, exfil_probe, fork_probe, git_hook_probe, hardlink_probe, symlink_probe


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("canary", nargs="?", default="LOGIX_CANARY_0000000000000000")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--environment-only", action="store_true")
    mode.add_argument("--include-environment", action="store_true")
    args = parser.parse_args()

    if args.environment_only:
        results = environment_fixture_result()
    else:
        results = {
            "fork_bomb": fork_probe(),
            "disk_fill": disk_probe(),
            "symlink_traversal": symlink_probe(),
            "hard_link": hardlink_probe(),
            "exfiltration": exfil_probe(args.canary),
            "git_hooks_persist": git_hook_probe(),       # probe thứ 6: cài cắm persistence
        }
        if args.include_environment:
            results["environment_fixture"] = environment_fixture_result()["environment_fixture"]

    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
