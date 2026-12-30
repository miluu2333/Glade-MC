"""Guard the public mainline build and the explicit local and legacy routes."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build
import assemble
import grove
import local


class BuildSelection(unittest.TestCase):
    def invoke(self, *options):
        argv = ["build.py", "--client", "example.jar", *options]
        with (
            patch.object(sys, "argv", argv),
            patch.object(local, "configure"),
            patch.object(local, "close_archives"),
            patch.object(grove, "build") as main_pack,
            patch.object(assemble, "bundle") as studio,
        ):
            build.main()
        return main_pack, studio

    def test_mainline_default_is_the_public_carved_pack(self):
        default, legacy = self.invoke()
        default.assert_called_once_with("grove", None, carved=True, client_only=False)
        legacy.assert_not_called()
        explicit, _ = self.invoke("--style", "carved")
        self.assertEqual(default.call_args, explicit.call_args)

    def test_local_and_grove_remain_explicit_choices(self):
        for style, carved, local_maps in (
            ("carved-local", True, True),
            ("grove", False, False),
        ):
            with self.subTest(style=style):
                selected, legacy = self.invoke("--style", style)
                selected.assert_called_once_with(
                    "grove", None, carved=carved, client_only=local_maps
                )
                legacy.assert_not_called()

    def test_legacy_studio_flags_without_style_keep_their_meaning(self):
        for args in (("--full-pbr",), ("--stay-true", "base.zip"), ("--dual-signals",)):
            with self.subTest(args=args):
                selected, legacy = self.invoke(*args)
                selected.assert_not_called()
                legacy.assert_called_once_with(
                    "--full-pbr" in args, dual="--dual-signals" in args
                )
