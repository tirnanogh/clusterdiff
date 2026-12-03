"""Command-line entry point."""

import argparse
from collections.abc import Sequence

from clusterdiff import __version__


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="clusterdiff",
        description="Compare images, tolerating anti-aliasing noise but not real changes.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    parser.print_help()
    return 0
