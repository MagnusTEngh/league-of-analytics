#!/usr/bin/env bash
set -euo pipefail

echo "Running pytest..."
cd python
uv run pytest
