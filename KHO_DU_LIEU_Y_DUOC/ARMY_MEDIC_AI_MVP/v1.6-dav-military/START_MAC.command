#!/bin/bash
set -e
cd "$(dirname "$0")"
if [[ "$(uname -s)" != Darwin || "$(uname -m)" != arm64 ]]; then echo "Khởi chạy Mac ARM64 yêu cầu macOS Apple Silicon."; exit 1; fi
PYTHON="${PYTHON_ARM64:-python3}"
"$PYTHON" -c 'import platform,sys,sqlite3; assert platform.machine()=="arm64" and sys.version_info >= (3,10); print("SQLite",sqlite3.sqlite_version)'
exec "$PYTHON" app.py
