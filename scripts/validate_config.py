#!/usr/bin/env python3
"""Validate a video-workflow config without requiring the paths to exist."""
import json, os, shutil, sys

REQUIRED = ["assetsRoot", "outputRoot", "python", "ffmpeg", "ffprobe",
            "fonts", "bgm", "outline", "ledger", "browser"]

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "config", "config.example.json")
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    missing = [k for k in REQUIRED if k not in cfg]
    print("config:", os.path.abspath(path))
    print("missing keys:", missing or "none")
    for key in ("assetsRoot", "outputRoot", "python"):
        value = cfg.get(key, "")
        ok = bool(value) and not str(value).startswith("/path/to") and os.path.exists(str(value))
        print(f"{key}: {'OK' if ok else 'needs setup'} ({value})")
    for name in ("bold", "regular"):
        value = cfg.get("fonts", {}).get(name, "")
        ok = bool(value) and not str(value).startswith("/path/to") and os.path.exists(str(value))
        print(f"font.{name}: {'OK' if ok else 'needs setup'}")
    for name in ("ffmpeg", "ffprobe"):
        print(f"binary.{name}: {shutil.which(str(cfg.get(name, ''))) or 'not on PATH'}")
    rounds = cfg.get("outline", {}).get("visitorReviewRounds", 2)
    print("ledger.target:", cfg.get("ledger", {}).get("target", "local"))
    print("visitorReviewRounds:", rounds)
    return 0 if not missing else 1

if __name__ == "__main__":
    raise SystemExit(main())
