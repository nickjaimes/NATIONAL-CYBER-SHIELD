#!/usr/bin/env bash
set -euo pipefail
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
mkdir -p data/vault data/twin
python scripts/seed_data.py
echo "✔ bootstrap complete — run: source .venv/bin/activate && make test"
