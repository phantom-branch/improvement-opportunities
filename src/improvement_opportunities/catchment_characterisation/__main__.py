"""Export an explicit review subset from a sealed native run."""

import argparse
from pathlib import Path

from . import export_reviewed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--review", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--allow-synthetic",
        action="store_true",
        help="Offline fixture tests only; never send synthetic data to services",
    )
    args = parser.parse_args()
    print(
        f"Exported {export_reviewed(args.run, args.review, args.output, allow_synthetic=args.allow_synthetic)} reviewed catchment(s)"
    )


if __name__ == "__main__":
    main()
