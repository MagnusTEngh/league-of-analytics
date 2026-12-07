#!/usr/bin/env bash
set -euo pipefail

echo "Running ruff..."
cd python
uv run ruff check .
