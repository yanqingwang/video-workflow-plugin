# video_workflow (Hermes plugin)

Travel-video production workflow for Hermes. Registers:

- `video_workflow_guide` — the standard procedure or a reference section.
- `video_workflow_config` — locate/validate the per-machine config; return the example; create a starter.
- `video_workflow_ledger` — preview or append a ledger row (local) or return Feishu instructions (lark-mcp-bridge).
- CLI: `hermes video guide|config|ledger`.

## Install
Local directory: `hermes plugins install /home/wang/wk/code/hermes-video-workflow`
Validate: `hermes plugins validate /home/wang/wk/code/hermes-video-workflow`

## Config
Copy `workflow/config.example.json` to `<project>/.dsh/video-workflow.config.json` (or `~/.dsh/video-workflow/config.json`) and edit paths. The plugin never stores personal paths in code.

Ledger target is `local` or `feishu`; Feishu uses the `lark-mcp-bridge` MCP server after authorization.
