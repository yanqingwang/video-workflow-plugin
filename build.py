#!/usr/bin/env python3
"""Materialize portable artifacts from the single source tree.

Source of truth:
  workflow/   shared SKILL.md, references, config.example.json
  dsh-src/    DSH-only files (manifest, patch, locale, icon, README)
  hermes-src/ Hermes-only files (plugin.yaml, __init__.py, install.sh, README)
  scripts/    shared helper scripts

Outputs:
  dist/dsh-bundle/            full DSH bundle
  dist/hermes-video-workflow/ full Hermes plugin
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


def copy_tree(src: Path, dst: Path):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def main():
    DIST.mkdir(exist_ok=True)

    dsh = DIST / "dsh-bundle"
    copy_tree(ROOT / "dsh-src", dsh)
    copy_tree(ROOT / "workflow", dsh / "skills" / "video-workflow")
    (dsh / "config").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "workflow" / "config.example.json", dsh / "config" / "config.example.json")
    copy_tree(ROOT / "scripts", dsh / "scripts")
    (dsh / "tests").mkdir(exist_ok=True)
    shutil.copy2(ROOT / "tests" / "test_bundle.py", dsh / "tests" / "test_bundle.py")
    (dsh / "docs").mkdir(exist_ok=True)
    # Rewrite bundledSkillDir to this machine's absolute path for deterministic loading.
    patch = dsh / "cordis.patch.yml"
    lines = patch.read_text(encoding="utf-8").splitlines()
    out = []
    for line in lines:
        if line.strip().startswith("bundledSkillDir:"):
            indent = line[:len(line) - len(line.lstrip())]
            out.append(f"{indent}bundledSkillDir: {dsh / 'skills'}")
        else:
            out.append(line)
    patch.write_text("\n".join(out) + "\n", encoding="utf-8")

    hermes = DIST / "hermes-video-workflow"
    copy_tree(ROOT / "hermes-src", hermes)
    copy_tree(ROOT / "workflow", hermes / "workflow")

    print("built:")
    print(" ", dsh)
    print(" ", hermes)


if __name__ == "__main__":
    main()
