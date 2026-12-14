#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p evidence/logs
python3 -u scripts/smoke-test.py | tee evidence/logs/smoke-test.txt
