#!/bin/sh
# Rebuild the published single-file game from src/base + src/build/changes.json
set -e
cd "$(dirname "$0")/../.."
python3 src/build/build.py
