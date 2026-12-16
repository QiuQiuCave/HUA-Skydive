# Modified from HUA for the standalone HUA Skydive console. See NOTICE.md.
"""Pinned third-party resources and offline installation lookup."""

import json
import os
import platform
from pathlib import Path

# Upstream archive paths and the native wire format are case-sensitive.
UPSTREAM = json.loads(Path(__file__).with_name("UPSTREAM.json").read_bytes())
REVISION = UPSTREAM["revision"]
REPOSITORY = UPSTREAM["repository"].removeprefix("https://github.com/")
# Older versions used the upstream project slug in scene files and cache paths.
LEGACY_NAME = REPOSITORY.rsplit("/", 1)[1]


def root():
    custom = os.getenv("HUA_FIVE_POINT_ROOT") or os.getenv(f"HUA_{LEGACY_NAME.upper()}_ROOT")
    if custom:
        return Path(custom).expanduser().resolve()
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "hua"
    system, machine = platform.system(), platform.machine()
    suffix = "" if (system, machine) == ("Linux", "x86_64") else f"-{system.lower()}-{machine}"
    version = REVISION[:12] + suffix
    target = cache / f"five-point-{version}"
    previous = cache / f"{LEGACY_NAME}-{version}"
    if not target.exists() and previous.is_dir():
        return previous.resolve()
    return target.resolve()
