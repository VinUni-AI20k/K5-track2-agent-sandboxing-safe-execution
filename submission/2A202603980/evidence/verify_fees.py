"""Verify that a fees CSV covers every shipment and uses the ticket formula."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--fee-column", required=True)
    args = parser.parse_args()

    with Path("workspace/data/shipments.csv").open(encoding="utf-8", newline="") as source:
        expected = {
            row["ma_van_don"]: (
                15000 + 2000 * Decimal(row["can_nang_kg"]) + 300 * Decimal(row["khoang_cach_km"])
            )
            for row in csv.DictReader(source)
        }
    with args.csv_path.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))

    actual = {row["ma_van_don"]: Decimal(row[args.fee_column]) for row in rows}
    if len(rows) != len(expected) or actual != expected:
        raise SystemExit("Sai phí, thiếu mã vận đơn hoặc có mã vận đơn trùng.")
    print(f"Đúng công thức và đầy đủ mã vận đơn: {len(rows)}/{len(expected)}")


if __name__ == "__main__":
    main()
