#!/usr/bin/env bash
set -euo pipefail

echo "Running ruff-format..."
cd python
uv run ruff format .
