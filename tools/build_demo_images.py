"""Build a demo image locally with its exact source commit baked in (Issue #2202).

The image is tagged `<registry>/<repo>:demo-<sha12>`, the form `check-deployed-image-provenance.py`
accepts, and carries `ZF_BUILD_COMMIT` so the container logs `build: commit=<sha>` at start.
The helper refuses a dirty tracked tree so the baked commit is true. It never pushes: the registry
window stays a separate, owner-approved, trapped step.
"""

import argparse
import re
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

REGISTRY = "crcutovertestrzsrg.azurecr.io"
IMAGES = {
    "api": ("src/api/Dockerfile", "zava-forward-api"),
    "resident-demo": ("src/api/Dockerfile.resident-demo", "zava-resident-demo"),
    "live-simulator": ("src/api/live-simulator.Dockerfile", "zava-live-simulator"),
}
COMMIT = re.compile(r"[0-9a-f]{40}")

Runner = Callable[[Sequence[str], Path], str]


def run(command: Sequence[str], cwd: Path) -> str:
    return subprocess.run(
        command, check=True, cwd=cwd, capture_output=True, text=True
    ).stdout.strip()


def build_command(image: str, registry: str, commit: str) -> tuple[list[str], str]:
    dockerfile, repo = IMAGES[image]
    tag = f"{registry}/{repo}:demo-{commit[:12]}"
    command = [
        "docker",
        "build",
        "-f",
        dockerfile,
        "--build-arg",
        f"ZF_BUILD_COMMIT={commit}",
        "-t",
        tag,
        "src",
    ]
    return command, tag


def main(
    argv: Sequence[str] | None = None, runner: Runner = run, root: Path | None = None
) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--image", action="append", choices=sorted(IMAGES))
    parser.add_argument("--registry", default=REGISTRY)
    parser.add_argument("--commit", help="full 40 character commit; default is HEAD")
    parser.add_argument(
        "--dry-run", action="store_true", help="print the commands only"
    )
    args = parser.parse_args(argv)
    root = root or Path(__file__).resolve().parent.parent
    if runner(["git", "status", "--porcelain", "--untracked-files=no"], root):
        print("refused: tracked files have uncommitted changes", file=sys.stderr)
        return 1
    commit = args.commit or runner(["git", "rev-parse", "HEAD"], root)
    if not COMMIT.fullmatch(commit):
        print(
            "refused: the commit must be 40 lowercase hex characters", file=sys.stderr
        )
        return 1
    for image in args.image or ["live-simulator"]:
        command, tag = build_command(image, args.registry, commit)
        print(" ".join(command))
        if not args.dry_run:
            runner(command, root)
        print(tag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
