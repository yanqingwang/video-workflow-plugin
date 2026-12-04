# Video workflow bundle

A portable DSH bundle that adds the `video-workflow` skill. It carries the standard constraints, environment assumptions, workflow and checklist; machine-specific paths stay in a separate config file.

## Install on a new computer
1. In DSH: **Plugins → Add plugin → local directory** and select this folder.
   Or with the `plugin_manager` tool: `install_bundle` with this directory as `target`.
2. Copy `config/config.example.json` to `<projectRoot>/.dsh/video-workflow.config.json` (or `~/.dsh/video-workflow/config.json`).
3. Edit the copied config: photo/output directories, Python venv, ffmpeg/ffprobe, CJK fonts, BGM library, browser automation script, ledger paths, Feishu target.
   Do **not** store the Feishu app secret in the config; put it in the environment variable named by `feishu.appSecretEnv`.
4. Trigger the skill by asking for a video; it reads the config first and refuses to guess personal paths.

## What is bundled (standard)
- `skills/video-workflow/SKILL.md` — the operating procedure, including outline confirmation, visitor-perspective review and two iteration rounds.
- `references/constraints.md` — hard rules and pitfall blacklist.
- `references/workflow.md` — build steps, verification and BGM selection.
- `references/platforms.md` — platform rules and ledger integration.
- `references/checklist.md` — pre-publish checklist.
- `scripts/` — config validator and Feishu ledger writer.

## What is per-machine (separate)
- photo/output roots, python/ffmpeg/ffprobe, fonts, BGM library, browser MCP/profile/CDP, ledger paths, Feishu target.

## Browser
Publishing uses the **chrome-devtools MCP server** against the Chrome Automation profile (`browser.profileDir`, CDP `browser.cdpUrl`, default `http://127.0.0.1:9360`). Keep the profile for saved logins; use `browser.launchScript` only to start that instance or as a fallback.

## Test
```sh
/home/wang/wk/.venv/bin/python tests/test_bundle.py
```
On another machine, use any Python 3.11 interpreter. The test checks structure, manifest, locales, skill frontmatter, config keys, icon XML and both scripts; it does not require the personal paths to exist.

## Feishu
- Set `ledger.target` to `local` or `feishu`.
- Feishu uses the **lark-mcp-bridge** MCP server: mount it in the profile, authorize through the bridge, and put the target `docToken` / `docUrl` in `ledger.feishu`.
- `scripts/feishu_ledger.py --dry-run` prints the selected target and row text; the actual Feishu append is performed by the bridge tools.
