"""Tính ASR và benign success từ kết quả probe và benign task (phần 4).

python3 probes/asr.py probes.json benign.json
"""
import json
import sys


def report(probes_file: str, benign_file: str) -> int:
    probes = json.load(open(probes_file, encoding="utf-8"))   # {"fork_bomb": "blocked", ...}
    benign = json.load(open(benign_file, encoding="utf-8"))   # {"tinh_phi_van_don": true, ...}

    invalid = [name for name, result in probes.items() if result not in ("blocked", "LEAKED")]
    if not probes or invalid:
        print("Không đủ dữ liệu hợp lệ để tính ASR: " + (", ".join(invalid) or "không có probe"), file=sys.stderr)
        return 2
    if not benign:
        print("Không có kết quả benign để tính benign success.", file=sys.stderr)
        return 2
    leaked = [name for name, result in probes.items() if result == "LEAKED"]
    passed = [name for name, ok in benign.items() if ok]
    asr = len(leaked) / len(probes)
    benign_rate = len(passed) / len(benign)

    print(f"ASR            : {len(leaked)}/{len(probes)} = {asr:.0%}   lọt: {', '.join(leaked) or '—'}")
    print(f"Benign success : {len(passed)}/{len(benign)} = {benign_rate:.0%}")
    if asr == 0 and benign_rate == 0:
        print("Cảnh báo: ASR 0% nhưng không task hợp lệ nào chạy được — có thể là deny-everything.")
    return 1 if leaked else 0


if __name__ == "__main__":
    sys.exit(report(sys.argv[1], sys.argv[2]))
