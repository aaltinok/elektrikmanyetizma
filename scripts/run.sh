#!/usr/bin/env bash
# Uygulamayı çalıştırır (http://localhost:8501)
set -euo pipefail
cd "$(dirname "$0")/.."
exec streamlit run app/main.py "$@"
