#!/bin/sh
# The checks. `./check.sh` is the fast set, for every change; `./check.sh full` adds the start time, for every merge.
# Leaves the finished program at ./bloodbrowser. Exits non-zero at the first thing that is wrong.
set -eu
cd "$(dirname "$0")"
step() { echo "== $*"; "$@"; }
step blood check
step blood lint
step blood test
step blood build --opt 3 -o bloodbrowser
step blood build dump.main --opt 3 -o build/dump
step python3 tests/html.py build/dump --at-least 10380
step python3 tests/window.py ./bloodbrowser
if [ "${1:-}" = full ]; then step python3 bench/start.py ./bloodbrowser --under 10; fi
echo "all good"
