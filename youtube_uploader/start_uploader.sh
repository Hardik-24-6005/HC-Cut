#!/bin/bash
# ==============================================================================
# HC-Cut YouTube Auto-Uploader Launcher
# Double-click or run from anywhere to launch the automated YouTube uploader.
# ==============================================================================

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$( dirname "$DIR" )"

cd "$PROJECT_DIR" || exit 1

# Check if HC-Cut server is reachable
if ! curl -s --max-time 1 "http://127.0.0.1:8765/app/videos" > /dev/null 2>&1; then
    echo "⚠️ HC-Cut server does not appear to be running on port 8765."
    echo "Starting HC-Cut server in the background..."
    "$PROJECT_DIR/.venv/bin/python" -m hccut.app > /dev/null 2>&1 &
    sleep 2
fi

echo "🚀 Starting HC-Cut Automated YouTube Uploader..."
"$PROJECT_DIR/.venv/bin/python" "$DIR/run_browser_automation.py"
