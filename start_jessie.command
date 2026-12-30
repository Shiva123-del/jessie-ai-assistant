#!/bin/bash
# Starts a fresh Jessie in her own window
cd "$HOME/Desktop/Personal_AI_Jessie" || exit 1

# close any old Jessie that is still running
pkill -f "[l]ive\.py"
pkill -f "[w]indow\.py"
sleep 2

exec > >(tee start_log.txt) 2>&1        # keep a copy of messages to find errors
export PYTHONUNBUFFERED=1

# first time only: get the tool that makes her window
.venv/bin/python -c "import webview" 2>/dev/null ||
  .venv/bin/python -m pip install pywebview || { echo "Window tool not installed."; exit 1; }

.venv/bin/python window.py &
exec .venv/bin/python live.py
