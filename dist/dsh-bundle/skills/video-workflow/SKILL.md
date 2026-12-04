---
name: video-workflow
description: 基于照片与游记（或口述）制作中文游记短视频的标准工作流：素材核对、结构提纲、剪辑、游客视角两轮迭代、多平台发布与全局台账。当用户要求做/改/发视频时使用。
whenToUse: 做视频、改视频、生成封面、写视频标题描述、发布视频、更新视频台账。
---

# Video workflow

This skill is the operating procedure for travel videos. Standard rules are bundled; machine-specific paths are read from config.

## 1. Load configuration first

Look for, in order:
1. `<projectRoot>/.dsh/video-workflow.config.json`
2. `<userHome>/.dsh/video-workflow/config.json`
3. `config/config.example.json` inside this skill bundle (copy it and ask the user to edit before real work)

If no personal config exists, use the example only to explain required fields; do not hard-code paths from a previous computer. A local form UI ships with the workflow: `python scripts/config_ui.py` (opens http://127.0.0.1:8787) to view and edit the same config.

## 2. Required inputs

- **Photo space**: a directory of photos/short clips.
- **Travel note**: a Markdown/text note, or user-provided key facts.
  - If absent, ask the user for key facts first. Free narrative is allowed for tone and pacing, but **hard facts (places, names, plaques, prices, dates) must not be invented**.
- **Target platforms** and whether to **publish now** or only **prepare**.

## 3. Procedure

1. **Inventory and verify** — list media, group by time, map places; check corrupt/empty files and HEIC; read `references/constraints.md`.
2. **Outline** — produce a key-structure outline: shot order, per-shot caption, cover candidate, BGM candidate. Ask for confirmation when `outline.confirmBeforeBuild` is true.
3. **Build** — 1080×1920 / 30fps / burned captions / BGM / end card / cover. See `references/workflow.md`.
4. **Visitor review** — put yourself in a visitor's shoes: would they go, is the useful information enough, where would they swipe away? Ask 2–3 concrete questions, then **iterate two rounds** (`outline.visitorReviewRounds`).
5. **Deliverables** — final video, cover, title, description, hashtags. Keep paths in the config's `outputRoot`.
6. **Publish** — drive the Chrome automation profile through the **chrome-devtools MCP tools** (`list_pages` / `select_page` / `navigate_page` / `fill` / `click`), reusing the saved profile for platform logins. Do not bare-launch Chrome; if the MCP server is unavailable, fall back to `browser.launchScript` + `browser.cdpUrl`. Follow `references/platforms.md`; only click publish when the user asked. Always update the ledger.
7. **Ledger** — pick the target from `ledger.target`: `local` updates the Markdown ledger; `feishu` uses the **lark-mcp-bridge** MCP server (authorize first, then append to the configured document). Use `scripts/feishu_ledger.py --dry-run` to confirm the target and row text.

## 4. Deferred references

- `references/constraints.md` — hard constraints and the pitfall blacklist.
- `references/workflow.md` — build steps and verification.
- `references/platforms.md` — per-platform rules and ledger integration.
- `references/checklist.md` — pre-publish checklist.
- `config/config.example.json` — every personal setting.

Return concise status: files created, verification result, publication state, and what needs the user's confirmation.
