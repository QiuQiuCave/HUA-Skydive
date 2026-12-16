# Modified from HUA for the standalone HUA Skydive console. See NOTICE.md.
"""Verify native build selection offline, without fetching models or compiling C++."""

import argparse
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import ANY, MagicMock, patch

from hua.g1.controllers import LEGACY_NAME
from hua.g1.five_point import __main__ as installer


@patch.dict("sys.modules", {"hua.g1.five_point.bridge": MagicMock()})
@patch("builtins.print", MagicMock())
class InstallerTest(unittest.TestCase):
    def test_missing_dependencies_show_install_command_before_download(self):
        with (
            patch.object(installer, "find_spec", return_value=None),
            patch.object(installer, "build") as build,
            patch.object(argparse.ArgumentParser, "error", side_effect=SystemExit) as error,
            self.assertRaises(SystemExit),
        ):
            installer.setup(argparse.ArgumentParser())
        self.assertIn("pip install '.[five-point]'", error.call_args.args[0])
        build.assert_not_called()

    def test_native_build_and_cache(self):
        cases = (
            (
                "Linux",
                "x86_64",
                "",
                "linux-x64",
                "libonnxruntime.so.1.16.3",
                "$ORIGIN",
                ["c++", "-std=gnu++20"],
            ),
            (
                "Darwin",
                "arm64",
                "-darwin-arm64",
                "osx-arm64",
                "libonnxruntime.1.16.3.dylib",
                "@loader_path",
                ["clang++", "-arch", "arm64", "-std=c++20"],
            ),
        )
        for system, arch, suffix, package, library, origin, compiler in cases:
            with (
                self.subTest(system=system),
                tempfile.TemporaryDirectory() as tmp,
                patch.dict(os.environ, {"XDG_CACHE_HOME": tmp}, clear=True),
                patch("platform.system", return_value=system),
                patch("platform.machine", return_value=arch),
                patch("shutil.which", return_value=compiler[0]),
                patch.object(installer, "fetch") as fetch,
                patch.object(installer, "unpack"),
                patch("subprocess.run") as run,
            ):
                target = installer.root()
                name = f"five-point-{installer.REVISION[:12]}{suffix}"
                self.assertEqual(target, Path(tmp).resolve() / "hua" / name)
                installer.build(target)
                folder = f"onnxruntime-{package}-1.16.3"
                fetch.assert_any_call(ANY, f"{folder}.tgz")
                command = run.call_args.args[0]
                self.assertEqual(command[: len(compiler)], compiler)
                self.assertIn("-fno-fast-math", command)
                self.assertIn(f"-Wl,-rpath,{origin}/../../thirdparty/{folder}/lib", command)
                deploy = command[command.index("-o") + 1].parents[2]
                self.assertIn(deploy / "thirdparty" / folder / "lib" / library, command)
                previous = target.with_name(f"{LEGACY_NAME}-{installer.REVISION[:12]}{suffix}")
                if target.is_dir():
                    target.rename(previous)
                else:
                    previous.mkdir(parents=True)
                self.assertEqual(installer.root(), previous)
                os.environ["HUA_FIVE_POINT_ROOT"] = tmp
                self.assertEqual(installer.root(), Path(tmp).resolve())

    def test_unsupported_architecture_fails_before_download(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("platform.system", return_value="Darwin"),
            patch("platform.machine", return_value="x86_64"),
            patch.object(installer, "fetch") as fetch,
        ):
            with self.assertRaisesRegex(ValueError, "arm64"):
                installer.build(Path(tmp) / "unused")
            fetch.assert_not_called()
