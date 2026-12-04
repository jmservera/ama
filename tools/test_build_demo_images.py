import contextlib
import importlib.util
import io
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "build_demo_images", Path(__file__).with_name("build_demo_images.py")
)
assert SPEC and SPEC.loader
bdi = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bdi)

SHA = "0123456789abcdef0123456789abcdef01234567"


class Recorder:
    def __init__(self, dirty: str = "") -> None:
        self.dirty = dirty
        self.calls: list[list[str]] = []

    def __call__(self, command, cwd) -> str:
        self.calls.append(list(command))
        if command[:2] == ["git", "status"]:
            return self.dirty
        if command[:2] == ["git", "rev-parse"]:
            return SHA
        return ""


def invoke(argv, runner):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = bdi.main(argv, runner, Path("."))
    return code, out.getvalue(), err.getvalue()


class BuildDemoImagesTests(unittest.TestCase):
    def test_simulator_build_bakes_the_commit_and_prints_the_provenance_tag(
        self,
    ) -> None:
        runner = Recorder()
        code, out, _ = invoke([], runner)
        self.assertEqual(0, code)
        build = runner.calls[-1]
        self.assertEqual("docker", build[0])
        self.assertIn("src/api/live-simulator.Dockerfile", build)
        self.assertIn(f"ZF_BUILD_COMMIT={SHA}", build)
        self.assertEqual("src", build[-1])
        self.assertIn(
            f"{bdi.REGISTRY}/zava-live-simulator:demo-{SHA[:12]}", out.splitlines()[-1]
        )

    def test_dirty_tree_and_bad_commit_are_refused_without_building(self) -> None:
        dirty = Recorder(dirty=" M src/api/x.py")
        self.assertEqual(1, invoke([], dirty)[0])
        self.assertFalse([c for c in dirty.calls if c[0] == "docker"])
        bad = Recorder()
        self.assertEqual(1, invoke(["--commit", "main"], bad)[0])
        self.assertFalse([c for c in bad.calls if c[0] == "docker"])

    def test_dry_run_runs_no_docker_and_several_images_build_in_order(self) -> None:
        runner = Recorder()
        code, out, _ = invoke(
            ["--dry-run", "--image", "api", "--image", "resident-demo"], runner
        )
        self.assertEqual(0, code)
        self.assertFalse([c for c in runner.calls if c[0] == "docker"])
        self.assertIn("zava-forward-api:demo-", out)
        self.assertLess(out.index("zava-forward-api"), out.index("zava-resident-demo"))


if __name__ == "__main__":
    unittest.main()
