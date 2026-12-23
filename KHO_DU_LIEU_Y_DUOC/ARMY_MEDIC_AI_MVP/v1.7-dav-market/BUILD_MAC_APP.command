#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || { echo "Chạy trên Mac ARM64"; exit 1; }
PY="${PYTHON_ARM64:-python3}"
"$PY" -c 'import sys,platform; assert sys.version_info >= (3,10) and platform.machine()=="arm64"'
"$PY" mac/package_app.py 'ARMY MEDIC AI V1.7 DEMO.app'
/usr/bin/plutil -lint 'ARMY MEDIC AI V1.7 DEMO.app/Contents/Info.plist'
echo "Đã tạo .app chưa ký. Chưa chứng nhận chạy thực tế hoặc bảo mật."
