#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title PTT Document
# @raycast.mode fullOutput
# @raycast.refreshTime 0

# Optional parameters:
# @raycast.icon 📄
# @raycast.packageName Voice to Text

# Documentation:
# @raycast.description Push-to-Talk: Hold SPACE, speak, release to get formatted document
# @raycast.author Leo Martin

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Capture selected text BEFORE launching Python
source "$SCRIPT_DIR/capture_selection.sh"

source "$PROJECT_DIR/venv/bin/activate"
python3 "$PROJECT_DIR/voice_ptt.py" --mode quality --context document

# Restore clipboard
echo -n "$ORIGINAL_CLIPBOARD" | pbcopy
