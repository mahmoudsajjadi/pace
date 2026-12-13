"""Offline example: compare shipped synthetic CSV evaluation logs with PACE."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pace_adoption.cli import main as adoption_main


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="pace-csv-demo", help="Output directory (must not exist)")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    return adoption_main(
        [
            "compare-logs",
            "--target",
            str(root / "fixtures" / "demo" / "target.csv"),
            "--reference",
            str(root / "fixtures" / "demo" / "reference.csv"),
            "--category",
            "C",
            "--axis",
            "tokens",
            "--reducer",
            "vote",
            "--reasoning",
            "included",
            "--tol",
            "0.0",
            "--out",
            args.out,
        ]
    )


if __name__ == "__main__":
    raise SystemExit(main())
