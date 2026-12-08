"""Run all round-one experiments and persist each result."""

import argparse
from pathlib import Path

from common.experiments import DRIVERS, save


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("test/results"))
    args = parser.parse_args()
    failures = [item for item in DRIVERS if not save(item, args.out_dir / f"{item}.json")]
    if failures:
        print("Failed:", ", ".join(failures))
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
