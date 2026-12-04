# Video workflow (dual-target source)

One source tree builds two artifacts:

- **DSH bundle** → `dist/dsh-bundle` (install with Plugins → Add plugin or `plugin_manager install_bundle`)
- **Hermes plugin** → `dist/hermes-video-workflow` (install with `hermes plugins install` or copy into `~/.hermes/plugins/video_workflow`)

## Single source of truth
```
workflow/    SKILL.md, references/, config.example.json   ← edit here only
dsh-src/     DSH manifest / patch / locale / icon / README
hermes-src/  Hermes plugin.yaml / __init__.py / install.sh / README
scripts/     shared validate_config.py, feishu_ledger.py
tests/       DSH structural test
build.py     materialize dist/
test_all.py  build + test both targets
```

## Build and test
```sh
/home/wang/wk/.venv/bin/python build.py
/home/wang/wk/.venv/bin/python test_all.py
```

## Install
- DSH: add `dist/dsh-bundle` as a local plugin (or `plugin_manager install_bundle`).
- Hermes: `cd dist/hermes-video-workflow && ./install.sh` (copies to `~/.hermes/plugins/video_workflow`, validates, enables).

## Config UI
A portable local form ships inside the workflow: `python workflow/scripts/config_ui.py` (or `dist/.../workflow/scripts/config_ui.py`) serves http://127.0.0.1:8787. It reads and saves the same personal config, backs up the previous file, and shows path checks. `--selftest` renders without serving.

## Personal config
Both targets read the same file: `<project>/.dsh/video-workflow.config.json` or `~/.dsh/video-workflow/config.json`.
Ledger target is `local` or `feishu`; Feishu uses the `lark-mcp-bridge` MCP server after authorization.

## Install from GitHub
- DSH: add the `dist/dsh-bundle` directory from this repo (Plugins → Add plugin) or point `plugin_manager install_bundle` at it.
- Hermes: `hermes plugins install https://github.com/yanqingwang/video-workflow-plugin` with subdir `dist/hermes-video-workflow`, or clone and run `dist/hermes-video-workflow/install.sh`.
- Config UI: `python workflow/scripts/config_ui.py` → http://127.0.0.1:8787

Repo: https://github.com/yanqingwang/video-workflow-plugin
