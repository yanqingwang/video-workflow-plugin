#!/usr/bin/env bash
# Install this repository as an independent Hermes plugin.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${HERMES_HOME:-$HOME/.hermes}/plugins/video_workflow"
rm -rf "$DEST"; mkdir -p "$DEST"
cp "$SRC/plugin.yaml" "$SRC/__init__.py" "$SRC/README.md" "$DEST"/
cp -r "$SRC/workflow" "$DEST/workflow"
rm -rf "$DEST/workflow/__pycache__" "$DEST/__pycache__"
hermes plugins validate "$DEST"
hermes plugins enable video_workflow || true
hermes plugins show video_workflow >/dev/null && echo "installed and enabled: video_workflow"
exit 0
