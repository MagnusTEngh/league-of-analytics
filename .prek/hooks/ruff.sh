#!/usr/bin/env bash
set -euo pipefail

echo "Running ruff..."
uv run ruff check .
