<!-- Modified from HUA for the standalone HUA Skydive console. See NOTICE.md. -->
# HUA Skydive console

[中文](skydive_zh.md)

Control a simulated G1 in the MuJoCo kitchen with your keyboard or mouse. The console runs locally and includes no agent or model client.

## Start the console

Follow the [installation guide](../README.md#installation) to create and activate a virtual environment. On macOS, clear Linux graphics settings with `unset MUJOCO_GL PYOPENGL_PLATFORM`. Headless Linux defaults to EGL. From the repository root, install Skydive, check the [G1 assets](g1-assets.md) and open the console.

```sh
python -m pip install .
python -m hua.g1 check
hua-skydive
```

For subsequent sessions, run `hua-skydive` or the equivalent `python -m hua.g1 skydive`. The console defaults to HUA-Motion and task S1-A-T5. Keep the terminal open. If the browser doesn't open, copy the full **Console** URL. The server listens on `127.0.0.1` and picks a free port. Use `--viewer-port` to choose a port or `--no-browser` to open links manually.

- `--task "Raise your left hand."` displays and records a custom goal. The operator chooses each action.
- On macOS with a repository-local `.venv`, double-click [HUA-Console.command](../tools/HUA-Console.command) for the default console.

To control both wrists, use [Five-Point Whole-Body Control](../README.md#five-point), labeled **5-Point** in the console. Review the [model terms](../NOTICE.md) before setup. The first setup downloads the external model and builds the CPU tracker in your user cache. Add `--spectator` to either launch command for a second view.

```sh
python -m pip install '.[five-point]'
python -m hua.g1 setup-five-point
python -m hua.g1 check --controller five-point
hua-skydive --controller five-point
```

## Use one or two displays

The console shows the head, left wrist and side cameras. Click a thumbnail to enlarge it. **Details** shows measurements and **History** shows recent commands and results.

For a read-only 1280×720 view that follows G1 from the front left, double-click [HUA-Dual.command](../tools/HUA-Dual.command) on macOS or run the following command.

```sh
hua-skydive --spectator
```

macOS tries display 2 by default. Use `--spectator 1` for the primary display. Linux opens a browser window. macOS falls back to the browser if the requested display or native window is unavailable. Reopen the **Spectator** link from the terminal if needed. Double-click or press **F** for full screen and **H** to toggle the overlay. Return focus to **Console** to control G1.

## Move G1

Wait for **READY**. In **Command**, enter `L 0.5 0 0` and press **Return** to move the left tool tip forward 0.5 cm. Press **↑** to edit the last command. The simulation pauses between actions. During motion, previews update before measurements do. Check the next snapshot before acting again.

Use **centimeters** and **degrees**. Jaw width is in **millimeters**. Positive X points forward, Y left and Z up. Hand offsets start at the measured tool center point. HUA-Motion uses the current pelvis frame. In 5-Point, the origin lies on the ground below the last reference pelvis, with X aligned to its heading.

| Command | Effect |
| --- | --- |
| `F10` | Walk forward 10 cm. |
| `A -5 3` | Adjust back 5 cm and left 3 cm. |
| `T-15` | Turn right 15°. Use a positive angle to turn left. |
| `S5`, `S0` | Set squat depth to 5 cm or stand. In HUA-Motion, use `S0` before stepping or turning from a squat. |
| `L x y z [roll pitch yaw]` | Move the left tool tip. Optional rotations use fixed axes. |
| `R x y z [roll pitch yaw]` | In 5-Point, move the right tool tip. For example, `R 0 0 2` raises it by 2 cm. |
| `LC`, `LO` | Close or open the left gripper. To request both movement and a grip change, append `C` or `O` to an `L` command. |
| `END`, `ABORT reason` | Declare completion or record why you stopped. Both finish the current run. |

**Guide** shows the current limits. The table gives the maximum per command. The controller also checks reach and foot placement.

| Controller | Forward `F` | Combined displacement `A` | Turn `T` | Squat depth `S` |
| --- | --- | --- | --- | --- |
| HUA-Motion | 50 cm | 15 cm | ±90° | 0–20.6 cm |
| 5-Point | 250 cm | 250 cm | ±95° | From zero to the standing pelvis height minus 66 cm, typically 9.7 cm |

In **Jog**, each keypress or button click makes one adjustment. In 5-Point, choose **Left** or **Right** to inspect and move that wrist. Both controllers support the left gripper only.

| Keys | Action |
| --- | --- |
| W/S, A/D, Q/E | Forward/back, left/right, turn left/right |
| I/K, J/L, U/O | Move the selected hand forward/back, left/right, up/down |
| C/V | Close/open the left gripper. In 5-Point, select **Left** first. |
| 1, 2, 3 | Choose 0.5 cm / 1°, 2 cm / 5° (default), or 8 cm / 15° |

## Check each move

### HUA-Motion

- **Short steps and turns.** For translations up to 15 cm, the console uses pelvis displacement, estimated speed and heading to slow down and correct the step. Start with the 2 cm setting. A 0.5 cm request may only shift G1's weight. The console compensates for turn bias by direction and angle, then measures the error against your original request.
- **Wrist.** The console allows 0.2–5 seconds per wrist move in 20 ms increments, accounting for peak speed and joint limits. It uses joint readings and the robot model to check whether the left shoulder would press further into the torso. If rejected for this reason, try retracting or moving the arm outward. Check the cameras for clearance around furniture and objects.
- **Grip.** With `L 2 0 1 C`, the wrist moves first. If the approach falls short of the tracking checks below, the console cancels the pending 1.7-second gripper action. To inspect alignment before closing, send `L 2 0 1`, check the views, then send `LC`. Check the measured jaw width and whether the object moves with the hand.

### 5-Point

- Open **Details** to compare the **Reference** and **Measured** poses of the pelvis, both wrists and both ankles. Each row gives position in centimeters and roll, pitch and yaw in degrees. The distance in millimeters is the position error for that point. The wrist command receipt measures error at the tool tip.
- Steps and turns alternate support between the feet. Wrist and squat commands keep both ankle targets fixed. Check the measured position before adjusting again.
- A grip change appended to a move is part of the same action. The console reports tracking errors after that action finishes. To check alignment first, send the move and `LC` separately. The measured opening can read below zero after closing on empty space. Inspect the camera views and jaw width before lifting.

### Feedback for both controllers

**READY** means the console accepts input. After **REJECTED**, correct the command. **PARTIAL** can indicate a clipped action, a gripper issue or one of the tracking conditions below. Check the actual movement before making a correction. The console never automatically retries. These warnings leave the independent physics checks unchanged.

| Measurement | When the console reports a tracking issue |
| --- | --- |
| Base translation | No progress in the requested direction, or position error above 35% of the requested distance. The tolerance ranges from 3 to 30 mm. |
| Turn | No turn, a turn in the opposite direction, or angle error above 30% of the requested angle. The tolerance ranges from 0.5° to 3°. |
| Wrist | No progress along a requested translation, position error above 25% of the requested distance (3–10 mm tolerance), or orientation error above 3°. |

## Stop or correct a sequence

Enable sequences to join up to eight commands with `|`. If you include `END` or `ABORT`, place it last. The console checks the whole line for syntax, then uses a fresh observation for each step. Rejection, partial execution or loss of the submitting tab's connection cancels remaining steps. The spectator window cannot keep a sequence running.

**Stop** or **Esc** pauses after the active action and discards pending steps. HUA-Motion can also cancel a pending gripper segment. An active 5-Point action finishes its requested grip change before pausing. **Resume** waits for new input.

## Instructions for a keyboard operator

`--operator skydive` only labels the run metadata. It does not start or connect an agent. Add `--no-sequences` to accept one command at a time.

```sh
hua-skydive --operator skydive --no-sequences
```

Tell the operator whether the spectator view is allowed, then share these instructions.

> Use the visible HUA console to reach the displayed goal. Read Guide. In Command mode, enter one command in the console and press Return. Inspect the feedback and camera views before choosing the next move. Correct rejected or partial actions using the measured result. Use only the permitted windows. Enter END when you can see the goal is complete, or ABORT followed by a reason if you cannot proceed.

## Save and review

**Reset** saves the run and starts a fresh world. **End session** saves and shuts down the server. Closing the tab only disconnects it. Wait for the terminal to finish the independent physics review and video export.

Keep the links and local logs private. Each run in `runs/<session-directory>/<id>/` can contain the goal, submitted text, jog inputs, images and feedback. Inspect `events.jsonl`, `public/` and `replay.mp4` before sharing. Use `--output` to choose a new session directory.

Only S1-A-T5 gets a `passed` result in `verification.json`. Custom goals get diagnostics. For a read-only check, set `WORLD` to the folder containing `scene.json` and run the following command.

```sh
hua-skydive-review "$WORLD" --check
```

The equivalent Python command is `python -m hua.g1.skydive_review "$WORLD" --check`.

## Optional tests

Run the console tests, including the MuJoCo short-step test, from the repository root with the virtual environment active. After setting up 5-Point, add `HUA_TEST_FIVE_POINT=1` to include its native recording check.

```sh
HUA_TEST_G1=1 python -m unittest discover -s tests -p 'test_skydive*.py'
```

The [browser test](../tools/check_skydive_browser.cjs) resets and ends its session. Start a dedicated console with `hua-skydive --operator automation --no-browser`. To test 5-Point, add `--controller five-point` when starting the console. In a second terminal with Chrome, Node.js and `playwright-core` available, set `URL` to the full Console link and run the test from the repository root.

```sh
node tools/check_skydive_browser.cjs "$URL" runs/browser-test/screens
```

To test the follow view too, start a dedicated session with `hua-skydive --operator automation --no-browser --spectator`. The **Console** and **Spectator** links use different ports. Set `URL` and `SPECTATOR_URL` to their respective full links, then run the following command.

```sh
node tools/check_skydive_browser.cjs "$URL" runs/browser-test/screens "$SPECTATOR_URL"
```
