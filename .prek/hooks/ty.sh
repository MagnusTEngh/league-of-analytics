#!/usr/bin/env bash
set -euo pipefail

echo "Running ty..."
cd python
uv run ty check
