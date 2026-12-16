"""Private post-session evidence for the G1 operator console."""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from hua.g1.skydive_review import review


@unittest.skipUnless(find_spec("mujoco") and find_spec("numpy"), "install the g1 extra")
class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        (self.folder / "scene.json").write_text('{"scene":"kitchen"}')
        (self.folder / "outcome.txt").write_text("interrupted")

    def test_verify_points_console_recordings_to_their_own_checker(self):
        from hua.g1.__main__ import main
        from hua.g1.controllers import LEGACY_NAME

        for controller in ("motion", LEGACY_NAME):
            scene = {"provider": "SkydiveConsole", "scene": "kitchen", "controller": controller}
            (self.folder / "scene.json").write_text(json.dumps(scene))
            with (
                self.subTest(controller=controller),
                patch.object(sys, "argv", ["hua.g1", "verify", str(self.folder)]),
                patch.object(sys, "stderr", new_callable=io.StringIO) as stderr,
                self.assertRaises(SystemExit) as stopped,
            ):
                main()
            self.assertEqual(stopped.exception.code, 2)
            self.assertIn("hua.g1.skydive_review FOLDER --check", stderr.getvalue())

    def test_reject_unrecognized_controller_before_review(self):
        (self.folder / "scene.json").write_text('{"scene":"kitchen","controller":"unknown"}')
        with self.assertRaises(ValueError):
            review(self.folder)
        self.assertFalse((self.folder / "replay.mp4").exists())

    def test_system_ffmpeg_then_bundled_binary(self):
        from hua.g1.video import _ffmpeg

        with patch("shutil.which", return_value="/bin/ffmpeg"):
            self.assertEqual(_ffmpeg(), "/bin/ffmpeg")
        with (
            patch("shutil.which", return_value=None),
            patch("imageio_ffmpeg.get_ffmpeg_exe", return_value="/bundled/ffmpeg"),
        ):
            self.assertEqual(_ffmpeg(), "/bundled/ffmpeg")

    def test_audit_failure_keeps_movie_and_encoder_failure_preserves_it(self):
        def render(folder, path):
            self.assertEqual(folder, self.folder)
            path.write_bytes(b"movie")

        with (
            patch("hua.g1.kitchen_eval.audit", side_effect=ValueError("invalid recording")),
            patch("hua.g1.video.render", side_effect=render),
            self.assertRaisesRegex(ValueError, "invalid recording"),
        ):
            review(self.folder)
        replay = self.folder / "replay.mp4"
        self.assertEqual(replay.read_bytes(), b"movie")
        with (
            patch("hua.g1.kitchen_eval.audit"),
            patch("hua.g1.video.render", side_effect=RuntimeError("encoder failure")),
            self.assertRaisesRegex(RuntimeError, "encoder failure"),
        ):
            review(self.folder)
        self.assertEqual(replay.read_bytes(), b"movie")
        self.assertFalse((self.folder / "review_sha256.json").exists())

    def _early_exit(self, task, outcome, controller="motion"):
        from hua.g1.controllers import body_factory
        from hua.g1.kitchen_eval import WARMUP
        from hua.g1.video import FPS, _ffmpeg

        folder = self.folder
        with body_factory(controller)(None, folder) as body:
            body.warmup()
        scene = json.loads((folder / "scene.json").read_bytes())
        scene.update(task=task, provider="Skydive")
        (folder / "scene.json").write_text(json.dumps(scene))
        (folder / "outcome.txt").write_text(outcome)
        events = folder / "events.jsonl"
        events.write_text(json.dumps({"event": outcome}) + "\n")
        (folder / "summary.json").write_text(json.dumps({"outcome": outcome}))
        public = folder / "public"
        public.mkdir()
        (public / "trace.json").write_text(json.dumps({"turns": [], "task": task}))
        report = review(folder)
        manifest = json.loads((folder / "review_sha256.json").read_bytes())
        self.assertIn("summary.json", manifest)
        self.assertIn("public/trace.json", manifest)
        self.assertEqual(report["steps"], WARMUP)
        self.assertEqual(report, json.loads((folder / "verification.json").read_bytes()))
        self.assertEqual(report, review(folder, check=True))
        self.assertEqual(list(public.iterdir()), [public / "trace.json"])
        movie = folder / "replay.mp4"
        frames = subprocess.check_output(
            [_ffmpeg(), "-v", "error", "-nostdin", "-i", movie, "-f", "framehash", "-"]
        ).splitlines()
        self.assertEqual(sum(line.startswith(b"0,") for line in frames), WARMUP * FPS // 1000)
        events.write_text("")
        with self.assertRaisesRegex(ValueError, "evidence differs"):
            review(folder, check=True)
        return report

    @unittest.skipUnless(os.getenv("HUA_TEST_G1") == "1", "set HUA_TEST_G1=1 for MuJoCo")
    def test_motion_reset_without_a_decision(self):
        from hua.g1.kitchen_eval import TASK

        report = self._early_exit(TASK, "reset")
        self.assertFalse(report["passed"])
        self.assertFalse(report["placement_complete"])

    @unittest.skipUnless(os.getenv("HUA_TEST_G1") == "1", "set HUA_TEST_G1=1 for MuJoCo")
    def test_custom_goal_is_diagnostic_only(self):
        report = self._early_exit("Stay here.", "abort")
        self.assertTrue(report["diagnostics_only"])
        self.assertTrue({"physical_goal", "placement_complete", "passed"}.isdisjoint(report))

    @unittest.skipUnless(os.getenv("HUA_TEST_FIVE_POINT") == "1", "enable the five-point test")
    def test_five_point_custom_goal_is_diagnostic_only(self):
        report = self._early_exit("Stay here.", "abort", "five-point")
        self.assertTrue(report["diagnostics_only"])
        self.assertTrue({"physical_goal", "placement_complete", "passed"}.isdisjoint(report))
