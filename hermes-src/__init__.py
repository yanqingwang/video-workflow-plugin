"""video_workflow plugin — travel-video production workflow for Hermes.

Registers three tools and a ``hermes video`` command group. Standard workflow text is bundled
under ``workflow/``; machine-specific paths come from a config file, never from this package.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

PLUGIN_DIR = Path(__file__).resolve().parent
WORKFLOW_DIR = PLUGIN_DIR / "workflow"
SECTIONS = {
    "constraints": "references/constraints.md",
    "workflow": "references/workflow.md",
    "platforms": "references/platforms.md",
    "checklist": "references/checklist.md",
}


def _project_root() -> Path:
    p = Path.cwd().resolve()
    for parent in (p, *p.parents):
        if (parent / ".git").exists():
            return parent
    return p


def _config_candidates() -> list[Path]:
    home = Path.home()
    return [
        _project_root() / ".dsh" / "video-workflow.config.json",
        home / ".dsh" / "video-workflow" / "config.json",
    ]


def _find_config() -> Path | None:
    for p in _config_candidates():
        if p.is_file():
            return p
    return None


def _read_workflow(rel: str) -> str:
    p = WORKFLOW_DIR / rel
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def _guide(section: str = "all") -> str:
    if section in SECTIONS:
        return _read_workflow(SECTIONS[section])
    parts = [_read_workflow("SKILL.md")]
    parts.append("\n\n---\nDeferred references (call video_workflow_guide with section=...):\n")
    parts.extend(f"- {name}: {rel}" for name, rel in SECTIONS.items())
    return "\n".join(parts)


def _config_report() -> dict[str, Any]:
    found = _find_config()
    example = WORKFLOW_DIR / "config.example.json"
    if found is None:
        return {"found": False, "searched": [str(p) for p in _config_candidates()],
                "example": str(example), "action": "copy the example to one of the searched paths and edit it"}
    try:
        cfg = json.loads(found.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return {"found": True, "path": str(found), "error": f"invalid JSON: {exc}"}
    checks = {}
    for key in ("assetsRoot", "outputRoot", "python"):
        value = str(cfg.get(key, ""))
        checks[key] = bool(value) and not value.startswith("/path/to") and os.path.exists(value)
    for name in ("bold", "regular"):
        value = str(cfg.get("fonts", {}).get(name, ""))
        checks["font_" + name] = bool(value) and not value.startswith("/path/to") and os.path.exists(value)
    return {"found": True, "path": str(found), "checks": checks,
            "ledger_target": cfg.get("ledger", {}).get("target", "local"),
            "browser_mcp": cfg.get("browser", {}).get("mcpServer", "chrome-devtools")}


def _ledger(row: str, ledger_type: str = "video", dry_run: bool = True) -> str:
    found = _find_config()
    if found is None:
        return json.dumps({"ok": False, "error": "no config found; run video_workflow_config first"}, ensure_ascii=False)
    cfg = json.loads(found.read_text(encoding="utf-8"))
    ledger = cfg.get("ledger", {})
    target = ledger.get("target", "local")
    if target == "feishu":
        fs = ledger.get("feishu", {})
        return json.dumps({"ok": True, "target": "feishu", "mcpServer": fs.get("mcpServer", "lark-mcp-bridge"),
                           "docToken": fs.get("docToken", ""), "docUrl": fs.get("docUrl", ""),
                           "next": "authorize lark-mcp-bridge, then append this row to the configured document",
                           "row": row}, ensure_ascii=False, indent=2)
    key = "localVideoLedger" if ledger_type == "video" else "localTextLedger"
    path = ledger.get(key, "")
    if not path or path.startswith("/path/to"):
        return json.dumps({"ok": False, "error": f"{key} not configured"}, ensure_ascii=False)
    if dry_run:
        return json.dumps({"ok": True, "target": "local", "path": path, "dry_run": True, "row": row,
                           "next": "re-run with dry_run=false to append"}, ensure_ascii=False, indent=2)
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(("\n" if p.stat().st_size else "") + row + "\n")
    return json.dumps({"ok": True, "target": "local", "path": str(p), "appended": row}, ensure_ascii=False)


# ---- tool schemas ----
def _schema(name: str, description: str, props: dict[str, Any], required=None) -> dict[str, Any]:
    params: dict[str, Any] = {"type": "object", "properties": props}
    if required:
        params["required"] = required
    params["additionalProperties"] = False
    return {"name": name, "description": description, "parameters": params}


GUIDE_SCHEMA = _schema(
    "video_workflow_guide",
    "Return the standard travel-video workflow, or one reference section (constraints, workflow, platforms, checklist). Use before making or publishing a video.",
    {"section": {"type": "string", "enum": ["all", *SECTIONS.keys()],
                 "description": "Which part to return. Default all returns the procedure plus the reference index."}})

CONFIG_SCHEMA = _schema(
    "video_workflow_config",
    "Report the video-workflow config location and whether paths are ready. Optionally return the example JSON or create a starter config in the project's .dsh directory.",
    {"action": {"type": "string", "enum": ["show", "example", "create"],
                "description": "show (default): report the resolved config and path checks. example: return the example JSON. create: write the example to <project>/.dsh/video-workflow.config.json if absent."}})

LEDGER_SCHEMA = _schema(
    "video_workflow_ledger",
    "Prepare or append a ledger row. Uses ledger.target: local writes the Markdown ledger; feishu returns instructions for the lark-mcp-bridge MCP server. Defaults to a dry run.",
    {"row": {"type": "string", "description": "Ledger line, e.g. 2026-12-04 | V-TY-4 | 抖音 | 已发布"},
     "ledger_type": {"type": "string", "enum": ["video", "text"], "description": "Which local ledger. Default video."},
     "dry_run": {"type": "boolean", "description": "Default true; set false to actually append to the local ledger."}},
    required=["row"])


def _h_guide(args: dict, **_kw) -> str:
    return _guide(str(args.get("section") or "all"))


def _h_config(args: dict, **_kw) -> str:
    action = str(args.get("action") or "show")
    if action == "example":
        return (WORKFLOW_DIR / "config.example.json").read_text(encoding="utf-8")
    if action == "create":
        dest = _project_root() / ".dsh" / "video-workflow.config.json"
        if dest.exists():
            return json.dumps({"ok": True, "path": str(dest), "note": "already exists"}, ensure_ascii=False)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text((WORKFLOW_DIR / "config.example.json").read_text(encoding="utf-8"), encoding="utf-8")
        return json.dumps({"ok": True, "path": str(dest), "note": "created from example; edit the paths"}, ensure_ascii=False)
    return json.dumps(_config_report(), ensure_ascii=False, indent=2)


def _h_ledger(args: dict, **_kw) -> str:
    return _ledger(str(args["row"]), str(args.get("ledger_type") or "video"), bool(args.get("dry_run", True)))


# ---- CLI ----
def _cli_guide(args: argparse.Namespace) -> int:
    print(_guide(args.section))
    return 0


def _cli_config(args: argparse.Namespace) -> int:
    print(_h_config({"action": args.action}))
    return 0


def _cli_ledger(args: argparse.Namespace) -> int:
    print(_ledger(args.row, args.ledger_type, not args.no_dry_run))
    return 0


def register_cli(subparser: argparse.ArgumentParser) -> None:
    subs = subparser.add_subparsers(dest="video_command")
    g = subs.add_parser("guide", help="Print the standard workflow or a section")
    g.add_argument("section", nargs="?", default="all", choices=["all", *SECTIONS.keys()])
    g.set_defaults(func=_cli_guide)
    c = subs.add_parser("config", help="Show config status, example, or create a starter")
    c.add_argument("action", nargs="?", default="show", choices=["show", "example", "create"])
    c.set_defaults(func=_cli_config)
    l = subs.add_parser("ledger", help="Preview or append a ledger row")
    l.add_argument("row", help="Ledger line text")
    l.add_argument("--ledger-type", default="video", choices=["video", "text"])
    l.add_argument("--no-dry-run", action="store_true", help="Actually append (local target only)")
    l.set_defaults(func=_cli_ledger)
    subparser.set_defaults(func=_video_command)


def _video_command(args: argparse.Namespace) -> int:
    if not getattr(args, "video_command", None):
        print("usage: hermes video {guide,config,ledger}")
        return 2
    return int(args.func(args) or 0)


def register(ctx) -> None:
    ctx.register_tool(name="video_workflow_guide", toolset="video_workflow", schema=GUIDE_SCHEMA,
                      handler=_h_guide, check_fn=lambda: True, emoji="🎬")
    ctx.register_tool(name="video_workflow_config", toolset="video_workflow", schema=CONFIG_SCHEMA,
                      handler=_h_config, check_fn=lambda: True, emoji="⚙️")
    ctx.register_tool(name="video_workflow_ledger", toolset="video_workflow", schema=LEDGER_SCHEMA,
                      handler=_h_ledger, check_fn=lambda: True, emoji="📒")
    ctx.register_cli_command(name="video", help="Travel-video workflow (guide, config, ledger)",
                             setup_fn=register_cli, handler_fn=_video_command,
                             description="Print the bundled workflow, check/create the per-machine config, and prepare or append ledger rows.")
