#!/bin/bash
# Helper script to capture selected text via clipboard
# Usage: source this script before calling Python

# Save original clipboard
export ORIGINAL_CLIPBOARD=$(pbpaste)

# Simulate Cmd+C to copy selected text
osascript -e 'tell application "System Events" to keystroke "c" using {command down}' 2>/dev/null
sleep 0.2

# Export selected text as environment variable for Python
export SELECTED_CONTEXT=$(pbpaste)
