#!/usr/bin/env python3
"""Structural self-test for the video-workflow bundle."""
import json, os, subprocess, sys, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors = []

def check(cond, msg):
    if not cond:
        errors.append(msg)

required = [
    "package.json", "cordis.patch.yml", "icon.svg",
    "locale/en.json", "locale/zh.json", "README.md",
    "skills/video-workflow/SKILL.md",
    "skills/video-workflow/references/constraints.md",
    "skills/video-workflow/references/workflow.md",
    "skills/video-workflow/references/platforms.md",
    "skills/video-workflow/references/checklist.md",
    "config/config.example.json",
    "scripts/validate_config.py", "scripts/feishu_ledger.py",
]
for rel in required:
    check(os.path.isfile(os.path.join(ROOT, rel)), "missing " + rel)

pkg = json.load(open(os.path.join(ROOT, "package.json"), encoding="utf-8"))
check(pkg.get("name") == "@local/video-workflow", "wrong package name")
check(pkg.get("dsh", {}).get("bundle", {}).get("patch") == "./cordis.patch.yml", "wrong patch path")
for f in pkg.get("files", []):
    if "*" not in f:
        check(os.path.exists(os.path.join(ROOT, f)), "files entry missing: " + f)

patch = open(os.path.join(ROOT, "cordis.patch.yml"), encoding="utf-8").read()
check("video-workflow-skills" in patch, "patch row missing")
check("bundledSkillDir" in patch, "bundled skill dir missing")
for line in patch.splitlines():
    if line.strip().startswith("bundledSkillDir:"):
        value = line.split(":", 1)[1].strip()
        check("!!js" in value, "bundledSkillDir must stay a portable !!js expression, got a hardcoded path")
        check("/home/wang/" not in value, "bundledSkillDir contains a machine-specific path")

for loc in ("en", "zh"):
    m = json.load(open(os.path.join(ROOT, "locale", loc + ".json"), encoding="utf-8"))
    check(bool(m.get("meta", {}).get("title")), loc + " title missing")
    check(bool(m.get("meta", {}).get("description")), loc + " description missing")

skill = open(os.path.join(ROOT, "skills/video-workflow/SKILL.md"), encoding="utf-8").read()
check(skill.startswith("---"), "SKILL.md frontmatter missing")
check("name: video-workflow" in skill, "SKILL.md name missing")
check("description:" in skill.split("---")[1], "SKILL.md description missing")

cfg = json.load(open(os.path.join(ROOT, "config/config.example.json"), encoding="utf-8"))
for key in ("assetsRoot", "outputRoot", "fonts", "bgm", "outline", "ledger", "browser"):
    check(key in cfg, "config key missing: " + key)
check(cfg.get("outline", {}).get("visitorReviewRounds") == 2, "visitor iteration rounds not 2")
check(cfg.get("ledger", {}).get("target") in ("local", "feishu"), "ledger target invalid")
check(cfg.get("ledger", {}).get("feishu", {}).get("mcpServer") == "lark-mcp-bridge", "lark bridge missing")
check(cfg.get("browser", {}).get("mcpServer") == "chrome-devtools", "chrome-devtools mcp missing")
check("cdpUrl" in cfg.get("browser", {}), "browser cdpUrl missing")

ET.parse(os.path.join(ROOT, "icon.svg"))

r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/validate_config.py")], capture_output=True, text=True)
check(r.returncode == 0, "validate_config failed: " + r.stdout + r.stderr)

r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/feishu_ledger.py"),
                    "--config", os.path.join(ROOT, "config/config.example.json"),
                    "--row", "test row", "--dry-run"], capture_output=True, text=True)
check(r.returncode == 0 and "TARGET:" in r.stdout, "ledger helper failed")

if errors:
    print("FAIL")
    print("\n".join(" - " + e for e in errors))
    raise SystemExit(1)
print("PASS: bundle structure, manifest, locales, skill, config, icon, scripts")
