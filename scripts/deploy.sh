#!/usr/bin/env bash
# Docker ile dağıtım: testler geçerse imaj üretilir ve servis başlatılır
set -euo pipefail
cd "$(dirname "$0")/.."
python -m pytest -q
docker compose up -d --build
echo "Servis http://localhost:8501 adresinde çalışıyor."
