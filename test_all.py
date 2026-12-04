#!/usr/bin/env python3
"""Build both artifacts, then test each one."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


def run(cmd, cwd=None):
    print("$", " ".join(map(str, cmd)))
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr)
        raise SystemExit(f"failed: {cmd}")
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "(no output)")


def main():
    run([sys.executable, str(ROOT / "build.py")])

    # DSH bundle structural test
    run([sys.executable, str(DIST / "dsh-bundle" / "tests" / "test_bundle.py")])

    # Hermes plugin validation and function smoke test
    hermes = DIST / "hermes-video-workflow"
    run(["hermes", "plugins", "validate", str(hermes)])

    spec = importlib.util.spec_from_file_location("hermes_vw", hermes / "__init__.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert "chrome-devtools" in mod._guide("all"), "guide missing chrome-devtools rule"
    assert "铁律" in mod._guide("constraints"), "constraints missing"
    report = mod._config_report()
    print("hermes config found:", report.get("found"))
    run([sys.executable, str(hermes / "workflow" / "scripts" / "config_ui.py"), "--selftest"])
    print("PASS: dual-build DSH + Hermes")


if __name__ == "__main__":
    main()
