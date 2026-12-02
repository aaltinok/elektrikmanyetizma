#!/usr/bin/env bash
# Tüm testleri çalıştırır
set -euo pipefail
cd "$(dirname "$0")/.."
exec python -m pytest "$@"
