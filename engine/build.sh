#!/bin/sh
# Builds ./bloodengine, the program that runs a page: the engine of github.com/context-dot-dev/blood-browser (MIT, see LICENSE
# in this folder) at one commit, with what a window needs (engine.patch and pkg here). Takes a few minutes and up to 21 GB of memory, once.
# Usage: engine/build.sh [CLONE]; without a clone of the engine it fetches one.
set -eu
cd "$(dirname "$0")/.."
AT=a6a2956
FROM=${1:-https://github.com/context-dot-dev/blood-browser.git}
HERE=$PWD; WORK=$HERE/build/engine
rm -rf "$WORK"; mkdir -p build
git clone -q "$FROM" "$WORK"
cd "$WORK"
git checkout -q --detach "$AT"
git apply "$HERE/engine/engine.patch"
cp -R "$HERE/engine/pkg" .
blood build app.main --release -o "$HERE/bloodengine.new"
mv "$HERE/bloodengine.new" "$HERE/bloodengine"
