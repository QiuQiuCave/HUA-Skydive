# Modified from HUA for the standalone HUA Skydive console. See NOTICE.md.
"""Install only the pinned 5-Point offline CPU target in the user's cache."""

import argparse
import hashlib
import platform
import shutil
import subprocess
import tarfile
import tempfile
from dataclasses import dataclass
from importlib.util import find_spec
from pathlib import Path
from urllib.request import urlopen

from .assets import REPOSITORY, REVISION, UPSTREAM, root


@dataclass(frozen=True)
class Runtime:
    folder: str
    sha256: str
    library: str
    origin: str
    compiler: tuple[str, ...]

    @property
    def rpath(self):
        return f"-Wl,-rpath,{self.origin}/../../thirdparty/{self.folder}/lib"


RUNTIMES = {
    ("Linux", "x86_64"): Runtime(
        "onnxruntime-linux-x64-1.16.3",
        "b072f989d6315ac0e22dcb4771b083c5156d974a3496ac3504c77f4062eb248e",
        "libonnxruntime.so.1.16.3",
        "$ORIGIN",
        ("c++", "-std=gnu++20"),
    ),
    ("Darwin", "arm64"): Runtime(
        "onnxruntime-osx-arm64-1.16.3",
        "30f3acaa17c51ccd7ae1f6c3d7ac3154031abb9f91a0eb834aeb804f097ce795",
        "libonnxruntime.1.16.3.dylib",
        "@loader_path",
        # Upstream initializes float PD arrays from doubles. Keep GCC's
        # conversions without rewriting policy_parameters.hpp or its gains.
        ("clang++", "-arch", "arm64", "-std=c++20", "-Wno-c++11-narrowing"),
    ),
}

RESOURCES = {
    "source.tgz": (
        f"https://codeload.github.com/{REPOSITORY}/tar.gz/{REVISION}",
        UPSTREAM["source_archive_sha256"],
    ),
    **{
        f"{runtime.folder}.tgz": (
            f"https://github.com/microsoft/onnxruntime/releases/download/v1.16.3/{runtime.folder}.tgz",
            runtime.sha256,
        )
        for runtime in RUNTIMES.values()
    },
    "json.hpp": (
        "https://raw.githubusercontent.com/nlohmann/json/v3.11.3/single_include/nlohmann/json.hpp",
        "9bea4c8066ef4a1c206b2be5a36302f8926f7fdc6087af5d20b417d0cf103ea6",
    ),
    "policy.tgz": (UPSTREAM["policy_archive"], UPSTREAM["policy_archive_sha256"]),
}


def fetch(folder, filename):
    url, expected = RESOURCES[filename]
    path = folder / filename
    print(f"Downloading {filename}", flush=True)
    with urlopen(url, timeout=120) as src, path.open("wb") as out:
        shutil.copyfileobj(src, out)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {filename}")
    return path


def unpack(archive, dest):
    # Only pinned regular files, never archive-provided links or permissions.
    with tarfile.open(archive) as tar:
        for item in tar:
            if not item.isfile():
                continue
            out = dest / item.name
            if not out.resolve().is_relative_to(dest.resolve()):
                raise ValueError("unsafe archive path")
            out.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(item) as src, out.open("wb") as target:
                shutil.copyfileobj(src, target)


def build(target):
    from .bridge import open_five_point

    if target.exists():
        with tempfile.TemporaryDirectory() as tmp, open_five_point(target, Path(tmp) / "check.log"):
            return
    runtime = RUNTIMES.get((platform.system(), platform.machine()))
    if not runtime:
        raise ValueError("Use native arm64 Python on macOS or x86-64 Python on Linux.")
    if not shutil.which(runtime.compiler[0]):
        raise ValueError("Install a C++20 compiler (macOS: Xcode Command Line Tools, Ubuntu: g++).")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        work = Path(tmp)
        unpack(fetch(work, "source.tgz"), work)
        tree = work / f"{REPOSITORY.split('/')[-1]}-{REVISION}"
        deploy = tree / "deploy"
        unpack(fetch(work, f"{runtime.folder}.tgz"), deploy / "thirdparty")
        include = work / "headers/nlohmann"
        include.mkdir(parents=True)
        fetch(work, "json.hpp").rename(include / "json.hpp")
        unpack(fetch(work, "policy.tgz"), tree)
        # Same sources, floating-point settings and ORT as the upstream CPU build.
        ort = deploy / "thirdparty" / runtime.folder
        src = deploy / "src/g1/g1_deploy_onnx_ref"
        binary = tree / UPSTREAM["executable"]
        binary.parent.mkdir(parents=True, exist_ok=True)
        print("Building 5-Point CPU tracker...", flush=True)
        subprocess.run(
            [
                *runtime.compiler,
                "-O3",
                "-DNDEBUG",
                "-fno-fast-math",
                "-I",
                include.parent,
                "-I",
                src / "include",
                "-I",
                deploy / "src",
                "-isystem",
                ort / "include",
                deploy / "offline/offline_policy.cpp",
                *(
                    src / "src" / f"{f}.cpp"
                    for f in ("fk", "sparse_observation", "state_logger", "file_sink")
                ),
                ort / "lib" / runtime.library,
                runtime.rpath,
                "-o",
                binary,
            ],
            check=True,
        )

        with open_five_point(tree, work / "check.log"):
            pass
        tree.rename(target)


def setup(parser):
    if any(find_spec(module) is None for module in ("numpy", "mujoco", "scipy")):
        parser.error("Install the 5-Point dependencies with pip install '.[five-point]'")
    target = root()
    print("5-Point model: CC BY-NC 4.0. See the model terms and attribution in NOTICE.md.")
    try:
        build(target)
    except (
        ValueError,
        OSError,
        subprocess.CalledProcessError,
        tarfile.TarError,
        RuntimeError,
    ) as exc:
        parser.error(str(exc))
    print("5-Point CPU tracker ready.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["setup"])
    parser.parse_args()
    setup(parser)


if __name__ == "__main__":
    main()
