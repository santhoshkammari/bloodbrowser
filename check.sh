#!/bin/sh
# The checks. `./check.sh` is the fast set, for every change; `./check.sh full` adds the start time and the layout tests,
# for every merge; those need a clone of web-platform-tests in $WPT, or beside this folder (see tests/layout.py).
# Leaves the finished program at ./bloodbrowser. Exits non-zero at the first thing that is wrong.
set -eu
cd "$(dirname "$0")"
step() { echo "== $*"; "$@"; }
step blood check
step blood lint $(find src -name '*.blood')
step blood test
step blood build --opt 3 -o bloodbrowser
step blood build dump.main --opt 3 -o build/dump
step blood build shoot.main --opt 3 -o build/shoot
step python3 tests/html.py build/dump
# The small engine in here, as when there is no engine beside the program; then the desktop browser with its engine.
step env BLOODBROWSER_ENGINE= python3 tests/window.py ./bloodbrowser
[ -x bloodengine ] || { echo "no ./bloodengine: make it with engine/build.sh (up to 21 GB of memory)"; exit 1; }
step python3 tests/shell.py ./bloodbrowser ./bloodengine
step python3 tests/pairs.py build/shoot
step python3 tests/harm.py build/shoot
if [ "${1:-}" = full ]; then
    step python3 bench/start.py ./bloodbrowser --under 10
    step python3 tests/layout.py build/shoot "${WPT:-../wpt}"
fi
echo "all good"
