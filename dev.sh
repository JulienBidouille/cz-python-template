#!/bin/sh
# Runs the app straight from source (no package), for development over SSH.
# The launcher is paused while the app runs, then restarted.
cd "$(dirname "$0")/src"
systemctl --user stop APPLaunch
trap 'systemctl --user start APPLaunch' EXIT INT TERM
python3 main.py "$@"
