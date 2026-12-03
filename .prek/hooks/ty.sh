#!/usr/bin/env bash
set -euo pipefail

echo "Running ty..."
uv run ty check
