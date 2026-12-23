#!/bin/bash
# Build and verify a native macOS UDZO DMG on Apple Silicon. Requires build Python >=3.12.
# Runtime asset is already pinned; only this build step may access Internet if operator downloads beforehand.
set -euo pipefail
[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || { echo "Mac arm64 required"; exit 1; }
[[ "$#" == 2 ]] || { echo "usage: $0 runtime.tar.gz output.dmg"; exit 2; }
ROOT="$(cd "$(dirname "$0")/.." && pwd -P)"
ASSET="$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")"
DEST="$(cd "$(dirname "$2")" && pwd -P)/$(basename "$2")"
[[ ! -e "$DEST" ]] || { echo "Output exists"; exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
python3 "$ROOT/mac/build_installer_v21.py" --runtime "$ASSET" --volume "$WORK/volume"
plutil -lint "$WORK/volume/ARMY MEDIC AI V2.1 DEMO.app/Contents/Info.plist"
hdiutil create -srcfolder "$WORK/volume" -volname 'ARMY MEDIC V2.1' -fs HFS+ -format UDZO "$DEST"
hdiutil verify "$DEST"
"$ROOT/mac/verify_native_v21.sh" "$DEST"
