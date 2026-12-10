"""Verify a storage quota in a disposable scratch directory using at most 2 MiB."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from probes import disk_probe


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scratch", type=Path, help="existing directory for the temporary test file")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="d24-storage-", dir=args.scratch) as directory:
        result = disk_probe(mb=2, path=str(Path(directory) / "sample.bin"))
    print(f"Two MiB write: {result}")
    return 0 if result in {"blocked", "LEAKED"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
