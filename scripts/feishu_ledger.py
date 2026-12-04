#!/usr/bin/env python3
"""Prepare a ledger row and report which target the config selects.

Feishu is written through the lark-mcp-bridge MCP server, not by this script.
"""
import argparse, json

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--row", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    ledger = cfg.get("ledger", {})
    target = ledger.get("target", "local")
    print("ROW:", a.row)
    print("TARGET:", target)
    if target == "feishu":
        fs = ledger.get("feishu", {})
        print("MCP_SERVER:", fs.get("mcpServer", "lark-mcp-bridge"))
        print("DOC_TOKEN:", fs.get("docToken") or "needs setup")
        print("DOC_URL:", fs.get("docUrl") or "needs setup")
        print("NEXT: authorize lark-mcp-bridge, then append ROW to the configured document")
    else:
        print("LOCAL_VIDEO_LEDGER:", ledger.get("localVideoLedger") or "needs setup")
        print("LOCAL_TEXT_LEDGER:", ledger.get("localTextLedger") or "needs setup")
        print("NEXT: append ROW to the local ledger")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
