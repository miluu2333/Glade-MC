"""Build a resource pack without launching or modifying the game."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--client", type=Path, required=True, help="Local, unmodified Java Edition 1.21.1 client JAR"
    )
    parser.add_argument(
        "--stay-true", type=Path, help="Build the overlay for the original Stay_True_1.21.zip"
    )
    parser.add_argument(
        "--full-pbr",
        action="store_true",
        help="Also calculate maps from local game and pack textures. For private use.",
    )
    parser.add_argument(
        "--dual-signals",
        action="store_true",
        help="Draw two smaller redstone numbers, facing opposite directions.",
    )
    parser.add_argument(
        "--prepare-base",
        action="store_true",
        help="Write a second, private copy of the local Stay True base for Continuity.",
    )
    parser.add_argument("--out", type=Path, help="Output directory (default: dist)")
    args = parser.parse_args()
    if args.prepare_base and not args.stay_true:
        parser.error("--prepare-base requires --stay-true")
    import local

    try:
        local.configure(args.client, args.stay_true, args.out)
        from assemble import bundle

        pack = bundle(args.full_pbr, dual=args.dual_signals)
        if args.prepare_base:
            from prepare_base import prepare

            prepare(pack)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    finally:
        local.close_archives()


if __name__ == "__main__":
    main()
