#!/bin/bash
set -euo pipefail
[[ "$(uname -s)" == Darwin ]] || { echo "Chạy trên macOS"; exit 1; }
[[ $# == 2 ]] || { echo "Dùng: $0 /path/to/volume /path/to/ARMY_MEDIC_V2_3.dmg"; exit 1; }
src="$1"; dst="$2"
[[ -d "$src/ARMY MEDIC AI V2.3 DEMO.app" && ! -e "$dst" ]] || { echo "Thiếu .app hoặc đầu ra đã có"; exit 1; }
hdiutil create -volname "ARMY MEDIC AI V2.3 DEMO" -srcfolder "$src" -format UDZO "$dst"
hdiutil verify "$dst"
shasum -a 256 "$dst"
