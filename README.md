# HUA Skydive

<p align="center">
  <a href="docs/media/highlight.mp4"><img src="docs/media/highlight.webp" width="896" alt="HUA Skydive on two displays as G1 carries the red can to the pantry rack"></a><br>
  <a href="docs/media/highlight.mp4"><strong>▶ Watch the highlight with sound</strong></a> · 1:41 · 1080p60 HDR · <a href="docs/media/highlight.mp4?raw=true">Download MP4</a>
</p>

[简体中文](README_zh.md) · [Operator guide](docs/skydive.md) · [G1 assets](docs/g1-assets.md) · [Licenses and credits](NOTICE.md)

Drive a simulated Unitree G1 through a MuJoCo kitchen using the keyboard and mouse. You can also give a separate computer-use agent the same browser controls. The console runs locally on Apple Silicon and Linux x86-64.

| Operator console | Live spectator view |
| --- | --- |
| [![Head, wrist and side cameras with measured wrist motion](docs/media/console.png)](docs/media/console.png) | [![G1 seen from the front left in the simulated kitchen](docs/media/spectator.png)](docs/media/spectator.png) |
| Choose a wrist, send a command and compare the target to the measured motion. | Follow the same run from a second display with a read-only camera. |

The default challenge is **S1-A-T5**. Take the red can from the dining table and put it on the upper shelf of the pantry rack. The physics clock pauses between commands. After the session, a separate verifier replays the recorded torques to check the grasp, transport and placement.

## Installation

Use native CPython 3.12 on Apple Silicon (macOS 14 or later) or Linux x86-64. Start in the repository root. Use a dedicated virtual environment because this distribution includes its own copy of the `hua` package.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install .
python -m hua.g1 check
hua-skydive
```

On a Mac, unset `MUJOCO_GL` and `PYOPENGL_PLATFORM` if they are configured for Linux. A headless Linux host needs EGL. The [operator guide](docs/skydive.md) covers remote access and the macOS launchers.

## First move

Wait for **READY**. In **Command**, type `L 0.5 0 0` and press Return. G1 should move its left tool tip forward by 0.5 cm. Check **Last action** for the measured displacement and error. Open **Jog** for keyboard controls.

For a second screen, start the console with `hua-skydive --spectator`. On a Mac, the front three-quarter view opens on display 2 by default. **End session** closes the server and starts the final review.

### Let Skydive operate the browser

Run `hua-skydive --operator skydive --spectator`. This labels the session. Start your computer-use agent separately and give it access to the operator window. The console has no model client and needs no API key.

> Use the HUA Skydive console to pick up the red can from the dining table and place it on the upper shelf. Read Guide first. Work one command at a time. Wait for READY, inspect the cameras and compare actual motion with your target before continuing. If an action is partial, check the measurements before retrying. Leave the session open for me to inspect.

## Five-Point

**HUA-Motion** is the default. **Five-Point Whole-Body Control** (`5-Point`) tracks the pelvis, both wrists and both ankles at 50 Hz. Both wrists can move independently. Only the left gripper accepts open and close commands.

Review the [third-party model terms](NOTICE.md) first. The optional weights are subject to [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Install the Xcode Command Line Tools on macOS or a C++20 compiler on Linux. The first setup fetches pinned archives, checks their hashes and builds the CPU tracker in the user cache. Later sessions can run offline.

```sh
python -m pip install '.[five-point]'
python -m hua.g1 setup-five-point
python -m hua.g1 check --controller five-point
hua-skydive --controller five-point --spectator
```

An empty close can produce a negative jaw width. The console displays **PARTIAL** and **Check jaw** so you can inspect the camera and readings before the next command.

## Replay and verify

After **End session**, open the world folder inside the printed session directory. It contains `replay.mp4`, `verification.json` and an integrity manifest. Use `hua-skydive-review PATH_TO_WORLD --check` to verify the saved evidence without overwriting it. Custom tasks receive diagnostics only.

To reproduce the kitchen benchmark offline using archived decisions, run either command from the repository root.

```sh
bash tools/check_g1_offline.sh motion
bash tools/check_g1_offline.sh five-point
```

The reference runs have 82,500 and 55,800 physics steps respectively. Compare the physical checks in `verified.json` separately from exact numerical hashes, which can vary across CPUs. See [tests and browser checks](docs/skydive.md#optional-tests).

## Credits

This standalone console uses the [HUA](https://github.com/QiuQiuCave/Humanoid-Use-Agent) G1 simulation. See [LICENSE](LICENSE), [NOTICE.md](NOTICE.md) and the [Unitree license](g1_description/LICENSE.unitree_ros). The optional third-party model and compiled runtime are installed separately.
