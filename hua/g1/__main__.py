# Modified from HUA for the standalone HUA Skydive console. See NOTICE.md.
"""Launch HUA Skydive or check an offline G1 kitchen recording."""

import argparse
import json
import os
from datetime import datetime
from importlib.util import find_spec
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from .controllers import CONTROLLERS, FIVE_POINT, normalize_controller
from .live import LiveViewer, add_viewer_options, configure_renderer


def _controller_options(parser):
    parser.add_argument(
        "--controller",
        type=normalize_controller,
        choices=CONTROLLERS,
        default="motion",
        help="HUA-Motion (default) or Five-Point Whole-Body Control",
    )


def _console_options(parser):
    parser.set_defaults(mode="skydive")
    _controller_options(parser)
    add_viewer_options(parser, always_on=True, default_port=0)
    parser.add_argument(
        "--operator",
        choices=("human", "automation", "skydive"),
        default="human",
        help="record who operates the keyboard (metadata only)",
    )
    parser.add_argument("--task", help="display and log a custom English instruction")
    parser.add_argument("--output", type=Path, help="new session directory")
    parser.add_argument("--no-sequences", action="store_true", help="only allow single commands")
    parser.add_argument(
        "--spectator",
        nargs="?",
        type=int,
        const=2,
        metavar="SCREEN",
        help="open a read-only front follow view (Mac display number, default 2)",
    )


def console_main():
    parser = argparse.ArgumentParser(
        prog="hua-skydive", description="Control G1 in a local browser with HUA Skydive."
    )
    _console_options(parser)
    _run(parser)


def main():
    parser = argparse.ArgumentParser(prog="python -m hua.g1", description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    _console_options(sub.add_parser("skydive", help="open the HUA Skydive console"))
    sub.add_parser("setup-five-point", help="install or check the optional 5-Point CPU tracker")
    _controller_options(sub.add_parser("check", help="check G1 assets, controller and kitchen"))

    demo = sub.add_parser("demo", help="replay the archived S1-A-T5 kitchen decisions offline")
    _controller_options(demo)
    add_viewer_options(demo)
    demo.add_argument("--scene", choices=("kitchen",), default="kitchen")
    demo.add_argument("--output", type=Path, help="new directory (default: unique under runs/)")
    demo.add_argument("--video", action="store_true", help="also render replay.mp4")

    check = sub.add_parser("verify", help="repeat protocol and torque checks for a saved demo")
    check.add_argument("folder", type=Path)
    film = sub.add_parser("video", help="render a saved run with FFmpeg")
    film.add_argument("folder", type=Path)
    film.add_argument("--view", choices=("follow", "hand"), default="follow")
    film.add_argument("--output", type=Path, required=True)
    _run(parser)


def _check(use_tracker):
    from .kitchen import kitchen

    kitchen()
    if use_tracker:
        from .five_point.assets import root
        from .five_point.bridge import open_five_point
        from .five_point.geometry import HZ

        with TemporaryDirectory() as tmp, open_five_point(root(), Path(tmp) / "check.log"):
            print(f"5-Point CPU ready at {HZ} Hz. G1 kitchen compiled.")
    else:
        print("Stable-1000 and G1 assets verified. S1-A-T5 kitchen compiled.")


def _demo(args):
    if args.controller == FIVE_POINT:
        from .five_point.episode import demo
    else:
        from .runtime import demo

    if args.output is None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        args.output = Path("runs") / f"{stamp}-demo-{token_hex(3)}"
    print(f"Episode directory: {args.output}", flush=True)
    with LiveViewer(args) as viewer:
        result = demo(args.output, scene=args.scene, viewer=viewer)
        if viewer:
            viewer.finish(result)
    print(json.dumps(result, indent=2), flush=True)
    if args.video:
        from .video import render

        render(args.output, args.output / "replay.mp4")
        print(f"Saved {args.output / 'replay.mp4'}")


def _run(parser):
    args = parser.parse_args()
    if args.mode == "skydive" and args.spectator is not None and args.spectator < 1:
        parser.error("--spectator requires a positive display number")
    if args.mode in ("demo", "skydive", "video"):
        # Even a headless demo renders the camera observations before each decision.
        configure_renderer(argparse.Namespace(viewer=True))
    if args.mode in ("demo", "skydive"):
        os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

    try:
        if args.mode == "setup-five-point":
            from .five_point.__main__ import setup

            setup(parser)
            return

        from .assets import verify_assets

        verify_assets()
        use_tracker = getattr(args, "controller", None) == FIVE_POINT
        if use_tracker:
            from .five_point.assets import root

            if find_spec("scipy") is None:
                parser.error("Install the 5-Point dependencies with pip install '.[five-point]'")
            if not root().is_dir():
                parser.error("Missing 5-Point installation. Run python -m hua.g1 setup-five-point")
        if args.mode == "check":
            _check(use_tracker)
        elif args.mode == "skydive":
            from .skydive import serve

            serve(args)
        elif args.mode == "demo":
            _demo(args)
        elif args.mode == "verify":
            from .runtime import verify_episode

            scene = json.loads((args.folder / "scene.json").read_bytes())
            if scene.get("provider") == "SkydiveConsole":
                parser.error(
                    "For a Skydive recording use python -m hua.g1.skydive_review FOLDER --check"
                )
            print(json.dumps(verify_episode(args.folder), indent=2))
        elif args.mode == "video":
            from .video import render

            render(args.folder, args.output, view=args.view)
    except (OSError, ValueError, ModuleNotFoundError) as exc:
        parser.error(str(exc))
    except KeyboardInterrupt:
        parser.exit(130, "Stopped.\n")


if __name__ == "__main__":
    main()
