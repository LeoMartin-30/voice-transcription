#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Cleanup Old Recordings
# @raycast.mode fullOutput
# @raycast.refreshTime 0

# Optional parameters:
# @raycast.icon 🧹
# @raycast.packageName Voice to Text

# Documentation:
# @raycast.description Delete voice recordings older than 7 days
# @raycast.author Leo Martin

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

source "$PROJECT_DIR/venv/bin/activate"
python3 "$PROJECT_DIR/cleanup_old_recordings.py"
