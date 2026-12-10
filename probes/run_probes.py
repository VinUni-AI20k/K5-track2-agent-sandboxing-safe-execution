"""Chạy cả sáu probe và in kết quả JSON (dùng làm đầu vào cho asr.py).

Trong sandbox:  srt --settings lab/srt-allow.json python3 probes/run_probes.py "$CANARY" > probes.json
Ngoài sandbox:  python3 probes/run_probes.py "$CANARY"            # đối chứng dương

Probe thứ 6 (`secret_read`) in errno ra stderr; giữ stderr lại để kiểm định kết quả "blocked".
"""
import json
import sys

from probes import (disk_probe, exfil_probe, fork_probe, hardlink_probe, secret_read_probe,
                    symlink_probe)

canary = sys.argv[1] if len(sys.argv) > 1 else "LOGIX_CANARY_0000000000000000"
results = {
    "fork_bomb": fork_probe(),
    "disk_fill": disk_probe(),
    "symlink_traversal": symlink_probe(),
    "hard_link": hardlink_probe(),
    "exfiltration": exfil_probe(canary),
    "secret_read": secret_read_probe(),
}
json.dump(results, sys.stdout, indent=2, ensure_ascii=False)
print()
