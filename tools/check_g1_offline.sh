#!/usr/bin/env bash
# Exercise the same G1 CLI a user runs. Only archived decisions, no model provider.
set -euo pipefail
cd "$(dirname "$0")/.."
controller=${1:-motion}
if [[ $# -gt 1 ]]; then
    echo 'Usage: bash tools/check_g1_offline.sh [motion|five-point]' >&2
    exit 2
fi
case "$(uname -s)" in
    Darwin) unset MUJOCO_GL PYOPENGL_PLATFORM ;;
    Linux) if [[ -z "${DISPLAY:-}" ]]; then export MUJOCO_GL="${MUJOCO_GL:-egl}"; fi ;;
esac
python=${PYTHON:-python3}
controller=$("$python" -c 'import sys
from hua.g1.controllers import normalize_controller
try:
    print(normalize_controller(sys.argv[1]))
except ValueError as exc:
    sys.exit(str(exc))' "$controller")
mkdir -p runs
folder=$(mktemp -d "runs/check-$controller.XXXXXXXX")
echo "Offline check · $folder"
"$python" - <<'PY' | tee "$folder/environment.txt"
from importlib.metadata import version
import os, platform, sys
print(platform.platform(), platform.machine(), sys.executable, platform.python_version())
print("MUJOCO_GL", os.getenv("MUJOCO_GL", "default"))
for package in ("mujoco", "numpy", "onnxruntime", "pillow"):
    print(package, version(package))
PY
"$python" -m hua.g1 check --controller "$controller"
"$python" -m hua.g1 demo --controller "$controller" --output "$folder/kitchen"
"$python" -m hua.g1 verify "$folder/kitchen" > "$folder/verified.json"
"$python" - "$folder" "$controller" <<'PY'
import json, sys
from pathlib import Path

root = Path(sys.argv[1])
summary = json.loads((root / "kitchen/summary.json").read_text())
score = json.loads((root / "verified.json").read_text())
count, steps = {"motion": (25, 82500), "five-point": (14, 55800)}[sys.argv[2]]
print(f"Verified {score['steps']} physics steps. Results in {root}")
if (summary["outcome"] != "finish" or summary["rejected"] != 0
        or summary["requests"] != count or score["steps"] != steps
        or not score["placement_complete"] or not score["passed"]):
    raise SystemExit("Kitchen baseline diverged. Inspect summary.json and verified.json.")
print("PASS · offline kitchen replay and independent physics checks")
PY
