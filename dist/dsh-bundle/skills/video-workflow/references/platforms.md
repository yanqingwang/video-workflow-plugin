## Browser automation (publishing)
Use the **chrome-devtools MCP server** to drive the Chrome Automation profile (independent profile, CDP at `browser.cdpUrl`, usually `http://127.0.0.1:9360`). Reuse that profile so platform logins persist. Do not launch a bare Chrome with a one-off profile. Prefer MCP page tools (`list_pages`, `select_page`, `navigate_page`, `take_snapshot`, `fill`, `click`, `evaluate_script`); use the `browser.launchScript` only to start the automation instance or when MCP is unavailable.

# Platform and ledger rules

## Platforms
- **Ctrip/携程**: video >= 15s; description >= 50 chars with concrete practical information; add the place check-in; cover must be legible; original content; never mention other platforms.
- **Douyin/抖音**: the web uploader has no reliable "sync to Toutiao/Xigua" switch; use the mobile app or upload separately.
- **Toutiao/今日头条**: vertical "small video" revenue requires the entitlement and publishing through Toutiao; synced posts may not earn.
- **Xiaohongshu/小红书**: currently rate-limited; record `待定` until the user confirms.
- **Bilibili**: set the category and cover before posting.
- **Baijiahao/百家号**: cover is mandatory.

## Ledger target (choose one)
`ledger.target` is either `local` or `feishu`.

- **local**: update `ledger.localVideoLedger` (videos) and `ledger.localTextLedger` (text articles).
- **feishu**: use the **lark-mcp-bridge** MCP server. Authorization and the target file are handled by that bridge; the config records `ledger.feishu.mcpServer` (default `lark-mcp-bridge`), `docToken`, and `docUrl`.

### Feishu procedure
1. Ensure the `lark-mcp-bridge` MCP server is mounted in the profile.
2. Authorize through the bridge (OAuth/user consent) the first time.
3. Specify the target document token or URL in the config.
4. Append a ledger line via the bridge's document tools.

If the bridge is unavailable, fall back to `local` and tell the user that Feishu synchronization was skipped.

## Ledger upkeep
After any publication or status change, update:
1. the summary row (platform cells = status + date),
2. the publication log,
3. the to-do list.

Statuses: 未成稿 / 成稿待发(稿) / 草稿已推 / 审核中 / 已发布 / 首发 / 已删除 / 已下线; `待定` for rate-limited Xiaohongshu.
