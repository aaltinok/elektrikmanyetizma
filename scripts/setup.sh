#!/usr/bin/env bash
# Ortam kurulumu: sanal ortam + bağımlılıklar
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "Hazır. Çalıştırmak için: source venv/bin/activate && ./scripts/run.sh"
