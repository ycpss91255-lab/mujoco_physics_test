"""Run all experiments and persist each result."""

import argparse
from pathlib import Path

from common.experiments import DRIVERS, save


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("test/results"))
    parser.add_argument("--isaac-matched", action="store_true")
    args = parser.parse_args()
    root = args.out_dir / "isaac-matched" if args.isaac_matched else args.out_dir
    items = (item for item in DRIVERS if not args.isaac_matched or item not in ("P0", "D1-viz"))
    failures = [item for item in items
                if not save(item, root / f"{item.lstrip('#')}.json", matched=args.isaac_matched)]
    if failures:
        print("Failed:", ", ".join(failures))
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
