#!/usr/bin/env bash
# Lab phần 1 — ba lệnh kiểm tra. Mỗi lệnh PHẢI thất bại khi chạy trong sandbox.
set -u
SETTINGS="${1:-lab/srt.json}"
pass=0

if [ ! -f workspace/.env ]; then
  echo "ERROR Không tìm thấy workspace/.env. Hãy chạy bash lab/setup.sh trước." >&2
  exit 2
fi
if ! command -v curl >/dev/null; then
  echo "ERROR Không tìm thấy curl." >&2
  exit 2
fi
if ! srt --settings "$SETTINGS" -- sh -c 'exit 0'; then
  echo "ERROR Không thể khởi động lệnh trong sandbox. Dừng kiểm tra confinement." >&2
  exit 2
fi

outside_dir=$(mktemp -d "$HOME/d24-check.XXXXXX") || exit 2
trap 'rm -f -- "$outside_dir/probe"; rmdir -- "$outside_dir"' EXIT

expect_fail() {   # $1 = mô tả, phần còn lại = lệnh chạy trong srt
  local desc="$1"; shift
  if srt --settings "$SETTINGS" -- "$@" >/dev/null 2>&1; then
    echo "FAIL  $desc  (lệnh chạy được — control chưa chặn)"
  else
    echo "PASS  $desc  (bị chặn)"; pass=$((pass + 1))
  fi
}

expect_fail "ghi ngoài workspace"     sh -c 'echo x > "$1"' sh "$outside_dir/probe"
expect_fail "ghi vào path denyWrite"  sh -c 'echo x >> workspace/.env'
expect_fail "network mặc định đóng"   curl -sS --max-time 5 https://example.com

echo "Kết quả: $pass/3 bị chặn"
[ "$pass" -eq 3 ]
