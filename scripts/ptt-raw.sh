#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title PTT Voice Raw
# @raycast.mode fullOutput
# @raycast.refreshTime 0

# Optional parameters:
# @raycast.icon 🎙️
# @raycast.packageName Voice to Text

# Documentation:
# @raycast.description Push-to-Talk: Hold SPACE to record, release to stop
# @raycast.author Leo Martin

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# RAW mode: No context capture, fast transcription only
source "$PROJECT_DIR/venv/bin/activate"
python3 "$PROJECT_DIR/voice_ptt.py" --mode fast --context raw
