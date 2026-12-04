#!/usr/bin/env bash
# Install this Hermes plugin for the current user and enable it.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${HERMES_HOME:-$HOME/.hermes}/plugins/video_workflow"
rm -rf "$DEST"; mkdir -p "$DEST"; cp -r "$SRC"/. "$DEST"/
rm -rf "$DEST/__pycache__"
hermes plugins validate "$DEST"
hermes plugins enable video_workflow || true
hermes plugins show video_workflow >/dev/null && echo "installed and enabled: video_workflow"
exit 0
