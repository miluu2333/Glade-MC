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
        help="Build Studio with local material maps. Vanilla and Fusion already include them.",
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
    parser.add_argument(
        "--style",
        choices=("carved", "carved-local", "carved-stack", "carved-signals", "carved-extras", "grove", "grove-stack", "vanilla", "fusion", "addons", "studio"),
        help="Default: carved (Carved 2.3, S1). Use carved-local for S2 or grove for 2.2.",
    )
    parser.add_argument("--models-dir", type=Path, help="Read four verified local packs for a stack build")
    parser.add_argument("--out", type=Path, help="Output directory (default: dist)")
    args = parser.parse_args()
    if not args.style:
        args.style = "studio" if args.stay_true or args.full_pbr or args.dual_signals else "carved"
    if args.models_dir and args.style not in ("grove-stack", "carved-stack"):
        parser.error("--models-dir requires --style grove-stack or carved-stack")
    if args.full_pbr and args.style != "studio":
        parser.error("--full-pbr is only used by --style studio. Vanilla and Fusion include local maps.")
    if args.style != "studio" and (args.stay_true or args.prepare_base):
        parser.error("Stay True is a separate option for --style studio")
    if args.dual_signals and args.style not in ("studio", "addons", "carved-signals"):
        parser.error("--dual-signals requires --style addons, carved-signals or studio")
    if args.prepare_base and not args.stay_true:
        parser.error("--prepare-base requires --stay-true")
    import local

    try:
        local.configure(args.client, args.stay_true, args.out)
        if args.style == "carved-extras":
            from options23 import build_options

            build_options()
            return
        if args.style in ("grove", "grove-stack", "carved", "carved-local", "carved-stack"):
            from grove import build

            build(
                args.style.removesuffix("-local").replace("carved", "grove"),
                args.models_dir,
                carved=args.style.startswith("carved"),
                client_only=args.style=="carved-local",
            )
            return
        if args.style != "studio":
            from profiles import build_profile

            build_profile(args.style, dual=args.dual_signals)
            return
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
