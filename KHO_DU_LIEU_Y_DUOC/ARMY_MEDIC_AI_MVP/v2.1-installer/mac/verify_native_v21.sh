#!/bin/bash
# Native offline smoke test: mount, copy .app, extract payload, execute real bundled arm64 Python & SQLite.
# No Gatekeeper bypass, no Developer ID signing/clinical acceptance implied.
set -euo pipefail
[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || { echo "Mac arm64 required"; exit 1; }
[[ "$#" == 1 ]] || exit 2
WORK="$(mktemp -d)"
MOUNT="$WORK/mount"
mkdir "$MOUNT"
mounted=0
cleanup() { if [[ $mounted == 1 ]]; then hdiutil detach "$MOUNT" >/dev/null || :; fi; rm -rf "$WORK"; }
trap cleanup EXIT
hdiutil verify "$1"
hdiutil attach "$1" -readonly -nobrowse -mountpoint "$MOUNT"
mounted=1
[[ "$(readlink "$MOUNT/Applications")" == /Applications ]]
ditto "$MOUNT/ARMY MEDIC AI V2.1 DEMO.app" "$WORK/ARMY MEDIC AI V2.1 DEMO.app"
hdiutil detach "$MOUNT"; mounted=0
RES="$WORK/ARMY MEDIC AI V2.1 DEMO.app/Contents/Resources"
[[ "$(shasum -a 256 "$RES/payload.tar.gz" | awk '{print $1}')" == "$(cat "$RES/payload.sha256")" ]]
mkdir "$WORK/payload"; tar -xzf "$RES/payload.tar.gz" -C "$WORK/payload"
PY="$WORK/payload/runtime/python/bin/python3.12"
"$PY" -I -B -c 'import sys,platform,sqlite3,ssl,fcntl; assert platform.machine()=="arm64"; assert sys.version_info[:3]==(3,12,16); assert sqlite3.connect(":memory:").execute("select 42").fetchone()[0]==42; print("Native runtime",sys.version, sqlite3.sqlite_version)'
"$PY" -I -B - "$WORK/payload" <<'PY'
import sys, pathlib, tempfile
p=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(p/'app'))
import desktop_v21 as d
with tempfile.TemporaryDirectory() as t:
 profile=d.private_dir(pathlib.Path(t)/'profile')
 dbpath,fresh=d.prepare(profile,p/'seed'/'seed.sqlite',(p/'seed'/'seed.sha256').read_text().strip())
 assert fresh and d.counts(d.DB(str(dbpath)))==d.CATALOG_EXPECT
 print("Native runtime dataset:",d.CATALOG_EXPECT)
PY
