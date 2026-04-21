"""Interactive demo command for pbar styles.

Run with:  python -m pbar
"""

import sys
import time
import argparse
from typing import List, Optional

from .core import pbar, ProgressBar
from .styles import list_styles, get_style


def demo_style(style_name: str, duration: float = 1.2) -> None:
    """Run a short demo of a single style."""
    style = get_style(style_name)
    total = 30

    if style.category == "spinner":
        # Spinner demo: indeterminate animation
        pb: ProgressBar[None] = pbar(total=total, style=style_name, desc=f"{style_name:15}")
        with pb:
            for _ in range(total):
                pb.update(1)
                time.sleep(duration / total)
    else:
        # Bar demo: determinate progress
        for _ in pbar(range(total), total=total, style=style_name, desc=f"{style_name:15}"):
            time.sleep(duration / total)


def run_demo(args: argparse.Namespace) -> None:
    """Main demo entry point."""
    print("\n  pbar  —  style showcase\n")

    styles: List[str]
    if args.style:
        styles = [args.style]
    else:
        # Show all bar + braille styles first, then spinners
        bars = [s for s in list_styles() if get_style(s).category in ("bar", "braille")]
        spins = [s for s in list_styles() if get_style(s).category == "spinner"]
        styles = bars + spins

    for name in styles:
        try:
            demo_style(name, duration=args.duration)
        except ValueError as exc:
            print(f"  skip {name}: {exc}", file=sys.stderr)

    print("\n  Done!\n")


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        prog="pbar-demo",
        description="Demonstrate pbar progress bar styles.",
    )
    parser.add_argument(
        "--style",
        metavar="NAME",
        help="Show only a specific style",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=1.2,
        help="Seconds per style demo (default: 1.2)",
    )
    args = parser.parse_args(argv)
    run_demo(args)


if __name__ == "__main__":
    main()
