#!/usr/bin/env python3
"""Local configuration UI for the video workflow (portable, stdlib only).

Usage:
  python config_ui.py                 # serve at http://127.0.0.1:8787
  python config_ui.py --port 9000
  python config_ui.py --config /path/to/video-workflow.config.json
  python config_ui.py --selftest      # render and validate without serving
"""
from __future__ import annotations

import argparse
import html
import json
import shutil
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

DEFAULTS = {
    "assetsRoot": "", "outputRoot": "", "python": "", "ffmpeg": "ffmpeg", "ffprobe": "ffprobe",
    "fonts": {"bold": "", "regular": ""},
    "bgm": {"libraryDir": "", "selectedTrack": ""},
    "outline": {"confirmBeforeBuild": True, "visitorReviewRounds": 2},
    "ledger": {"target": "local", "localVideoLedger": "", "localTextLedger": "",
               "feishu": {"mcpServer": "lark-mcp-bridge", "docToken": "", "docUrl": ""}},
    "browser": {"mcpServer": "chrome-devtools", "profileDir": "", "cdpUrl": "http://127.0.0.1:9360", "launchScript": ""},
}


def default_config_path() -> Path:
    p = Path.cwd().resolve()
    for parent in (p, *p.parents):
        if (parent / ".git").exists():
            return parent / ".dsh" / "video-workflow.config.json"
    return Path.home() / ".dsh" / "video-workflow" / "config.json"


def merge_defaults(cfg: dict) -> dict:
    out = json.loads(json.dumps(DEFAULTS))
    for k, v in (cfg or {}).items():
        out[k] = v if not isinstance(v, dict) else {**out.get(k, {}), **v}
    return out


def validate(cfg: dict) -> list[str]:
    issues = []
    for key in ("assetsRoot", "outputRoot", "python"):
        v = str(cfg.get(key, ""))
        if not v or v.startswith("/path/to"):
            issues.append(f"{key} 未设置")
        elif not Path(v).exists():
            issues.append(f"{key} 路径不存在：{v}")
    for n in ("bold", "regular"):
        v = str(cfg.get("fonts", {}).get(n, ""))
        if not v or v.startswith("/path/to") or not Path(v).exists():
            issues.append(f"字体 {n} 未就绪")
    if cfg.get("ledger", {}).get("target") not in ("local", "feishu"):
        issues.append("ledger.target 必须是 local 或 feishu")
    return issues


def render(cfg: dict, saved: bool = False) -> str:
    c = merge_defaults(cfg)
    e = html.escape
    issues = validate(c)
    msg = '<div class="ok">已保存 ✔</div>' if saved else ""
    warn = "".join(f"<li>{e(i)}</li>" for i in issues)
    warn = f'<div class="warn"><b>待处理：</b><ul>{warn}</ul></div>' if issues else '<div class="ok">配置检查通过</div>'

    def inp(name, value, ph=""):
        return f'<input name="{name}" value="{e(str(value))}" placeholder="{e(ph)}">'

    rows = [
        ("基础路径", [
            ("assetsRoot", "素材根目录", c["assetsRoot"]),
            ("outputRoot", "视频输出目录", c["outputRoot"]),
            ("python", "Python 解释器", c["python"]),
            ("ffmpeg", "ffmpeg", c["ffmpeg"]),
            ("ffprobe", "ffprobe", c["ffprobe"]),
        ]),
        ("字体", [("fonts.bold", "粗体字体", c["fonts"].get("bold", "")), ("fonts.regular", "常规字体", c["fonts"].get("regular", ""))]),
        ("BGM", [("bgm.libraryDir", "曲库目录（可空）", c["bgm"].get("libraryDir", "")), ("bgm.selectedTrack", "默认曲目文件", c["bgm"].get("selectedTrack", ""))]),
        ("流程", [("outline.visitorReviewRounds", "游客视角迭代轮数", c["outline"].get("visitorReviewRounds", 2))]),
        ("台账", [("ledger.localVideoLedger", "视频台账路径", c["ledger"].get("localVideoLedger", "")), ("ledger.localTextLedger", "文字台账路径", c["ledger"].get("localTextLedger", "")), ("ledger.feishu.docToken", "飞书文档 token", c["ledger"].get("feishu", {}).get("docToken", "")), ("ledger.feishu.docUrl", "飞书文档 URL", c["ledger"].get("feishu", {}).get("docUrl", ""))]),
        ("浏览器 / 发布", [("browser.profileDir", "Chrome Automation profile 目录", c["browser"].get("profileDir", "")), ("browser.cdpUrl", "CDP 地址", c["browser"].get("cdpUrl", "")), ("browser.launchScript", "启动脚本（兜底）", c["browser"].get("launchScript", ""))]),
    ]
    sections = []
    for title, fields in rows:
        inputs = "".join(f'<label><span>{e(lab)}</span>{inp(name, val)}</label>' for name, lab, val in fields)
        sections.append(f"<fieldset><legend>{e(title)}</legend>{inputs}</fieldset>")
    target = c["ledger"].get("target", "local")
    sel = "".join(f'<option value="{v}"{" selected" if target == v else ""}>{v}</option>' for v in ("local", "feishu"))
    confirm = "checked" if c["outline"].get("confirmBeforeBuild", True) else ""
    return f"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<title>Video workflow config</title>
<style>
body{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;max-width:960px;margin:24px auto;padding:0 16px;color:#222}}
h1{{font-size:20px}} fieldset{{border:1px solid #ddd;border-radius:8px;margin:14px 0;padding:12px}}
legend{{padding:0 8px;font-weight:600}} label{{display:grid;grid-template-columns:210px 1fr;gap:10px;align-items:center;margin:8px 0}}
input{{padding:8px;border:1px solid #bbb;border-radius:6px;width:100%;box-sizing:border-box}}
select{{padding:8px;border-radius:6px}} button{{background:#2b6cb0;color:#fff;border:0;border-radius:8px;padding:10px 18px;font-size:15px;cursor:pointer}}
.ok{{background:#e6fffa;border:1px solid #38b2ac;padding:10px;border-radius:8px;margin:10px 0}}
.warn{{background:#fffbea;border:1px solid #ecc94b;padding:10px;border-radius:8px;margin:10px 0}}
.muted{{color:#777;font-size:13px}}
</style></head><body>
<h1>视频工作流 · 配置维护</h1>
<p class="muted">配置文件：{e(str(CONFIG_PATH))}</p>
{msg}{warn}
<form method="post" action="/save">
{''.join(sections)}
<fieldset><legend>台账目标</legend><label><span>ledger.target</span><select name="ledger.target">{sel}</select></label>
<label><span>提纲先确认</span><input type="checkbox" name="outline.confirmBeforeBuild" value="1" {confirm} style="width:auto"></label></fieldset>
<button type="submit">保存配置</button>
</form>
<p class="muted">保存会先备份为 .bak；修改后 DSH 技能/Hermes 插件立即读取。</p>
</body></html>"""


CONFIG_PATH = default_config_path()


def load(path: Path) -> dict:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return json.loads(json.dumps(DEFAULTS))


def save(path: Path, cfg: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def set_path(cfg: dict, dotted: str, value) -> None:
    parts = dotted.split(".")
    cur = cfg
    for p in parts[:-1]:
        cur = cur.setdefault(p, {})
    if dotted == "outline.visitorReviewRounds":
        value = int(value or 2)
    cur[parts[-1]] = value


def form_to_cfg(form: dict, base: dict) -> dict:
    cfg = json.loads(json.dumps(base))
    for name, values in form.items():
        if name == "outline.confirmBeforeBuild":
            set_path(cfg, name, True)
        else:
            set_path(cfg, name, values[-1] if values else "")
    if "outline.confirmBeforeBuild" not in form:
        set_path(cfg, "outline.confirmBeforeBuild", False)
    return cfg


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        cfg = load(CONFIG_PATH)
        saved = "saved=1" in urlparse(self.path).query
        body = render(cfg, saved).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if urlparse(self.path).path != "/save":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        form = parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True)
        cfg = form_to_cfg(form, load(CONFIG_PATH))
        save(CONFIG_PATH, cfg)
        self.send_response(303)
        self.send_header("Location", "/?saved=1")
        self.end_headers()


def main():
    global CONFIG_PATH
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=None)
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    CONFIG_PATH = Path(a.config).expanduser() if a.config else default_config_path()
    if a.selftest:
        page = render(load(CONFIG_PATH))
        assert "视频工作流" in page and "assetsRoot" in page
        print("SELFTEST OK", CONFIG_PATH)
        return
    print(f"serving http://127.0.0.1:{a.port}  config={CONFIG_PATH}")
    HTTPServer(("127.0.0.1", a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
