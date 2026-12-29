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
    parser.add_argument("--out", type=Path, help="Output directory (default: dist)")
    args = parser.parse_args()
    import local

    try:
        local.configure(args.client, args.stay_true, args.out)
        from assemble import bundle

        bundle(args.full_pbr)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    finally:
        local.close_archives()


if __name__ == "__main__":
    main()
