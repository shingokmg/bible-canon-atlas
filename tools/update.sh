#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/validate.py
python3 tools/build.py
python3 tools/build_site.py
