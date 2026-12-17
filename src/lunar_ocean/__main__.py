"""Command-line renderer and profile publisher."""

import argparse
from datetime import UTC, datetime
from math import cos, tau
from pathlib import Path

from .moon import COUNT, phase
from .render import render

PROJECT = "https://github.com/hunterspires/hunterspires"


def describe(index: int) -> str:
    quarters = {0: "New moon", 12: "First quarter", 24: "Full moon", 36: "Last quarter"}
    return quarters.get(
        index,
        ("Waxing crescent", "Waxing gibbous", "Waning gibbous", "Waning crescent")[
            index // 12
        ],
    )


def profile(index: int) -> str:
    label = describe(index)
    light = round(50 * (1 - cos(tau * index / COUNT)))
    return (
        f'<img src="ocean.gif?phase={index}" width="100%" alt="{label} over a shimmering digital ocean">\n\n'
        f"**Lunar Ocean** · {label} · {light}% illuminated  \n"
        f"[Python source]({PROJECT}/tree/main/src/lunar_ocean) · "
        f"[How it works]({PROJECT}/blob/main/DESIGN.md) · "
        f"[GitHub Actions]({PROJECT}/actions/workflows/moon.yml)\n"
    )


def main():
    parser = argparse.ArgumentParser(
        description="Render the ocean from UTC or a lunar phase in turns."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--at", type=datetime.fromisoformat, help="ISO 8601 timestamp with UTC offset"
    )
    mode.add_argument(
        "--phase", type=float, help="0 = new, 0.25 = first quarter, 0.5 = full"
    )
    mode.add_argument(
        "--profile",
        action="store_true",
        help="Update the profile in the working directory",
    )
    parser.add_argument("--output", type=Path, default=Path("preview.gif"))
    args = parser.parse_args()
    if args.at and args.at.utcoffset() is None:
        parser.error("Include a time zone, e.g. 2026-12-17T05:43:00Z")
    value = (
        args.phase if args.phase is not None else phase(args.at or datetime.now(UTC))
    )
    if not 0 <= value < 1:
        parser.error("Phase must be in [0, 1)")
    if args.profile:
        index = round(value * COUNT) % COUNT
        render(index / COUNT, Path("ocean.gif"))
        Path("README.md").write_text(profile(index), encoding="utf-8")
    else:
        render(value, args.output)


if __name__ == "__main__":
    main()
