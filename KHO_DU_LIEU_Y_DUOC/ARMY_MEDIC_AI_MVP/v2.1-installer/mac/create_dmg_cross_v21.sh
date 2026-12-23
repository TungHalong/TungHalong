#!/bin/bash
# Cross-build via libdmg-hfsplus and Debian hfsprogs; optional native hdiutil check still required.
# Args: volume-dir, output-dmg, dmg tool, hfsplus tool, mkfs.hfsplus, fsck.hfsplus
set -euo pipefail
[[ "$#" == 6 ]] || exit 2
V="$(cd "$1" && pwd -P)"; D="$2"; DMG="$3"; H="$4"; MK="$5"; FSCK="$6"
[[ ! -e "$D" ]] || exit 1
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
IMG="$T/image.hfs"; CHECK="$T/check.hfs"; A="ARMY MEDIC AI V2.1 DEMO.app"
truncate -s 100M "$IMG"
"$MK" -s -v "ARMY MEDIC V2.1" "$IMG"
for d in "$A" "$A/Contents" "$A/Contents/MacOS" "$A/Contents/Resources"; do "$H" "$IMG" mkdir "/$d"; "$H" "$IMG" chmod 0755 "/$d"; done
files=("$A/Contents/Info.plist" "$A/Contents/MacOS/ArmyMedic" "$A/Contents/Resources/payload.tar.gz" "$A/Contents/Resources/payload.sha256" "HUONG_DAN_CAI_DAT.md")
for f in "${files[@]}"; do
 "$H" "$IMG" add "$V/$f" "/$f"
 if [[ "$f" == */MacOS/ArmyMedic ]]; then mode=0755; else mode=0644; fi
 "$H" "$IMG" chmod "$mode" "/$f"
done
"$H" "$IMG" symlink /Applications /Applications
# libdmg-hfsplus experimental: fsck sets HFSX folder count flag.
"$FSCK" -fy "$IMG" || :
"$FSCK" -fn "$IMG"
"$DMG" build "$IMG" "$D"
"$DMG" extract "$D" "$CHECK" 2
"$FSCK" -fn "$CHECK"
for f in "${files[@]}"; do "$H" "$CHECK" extract "/$f" "$T/out.bin"; cmp "$V/$f" "$T/out.bin"; echo "PASS roundtrip $f"; done
"$H" "$CHECK" ls /
"$H" "$CHECK" ls "/$A/Contents/MacOS"
# Absolute link target is checked by a raw, no-follow verifier or native mount (do not follow using libdmg).
if [[ -n "${HFS_RAW:-}" ]]; then "$HFS_RAW" "$CHECK" extract /Applications "$T/link.txt"; [[ "$(cat "$T/link.txt")" == /Applications ]]; echo "PASS raw Applications link"; fi
python3 - "$D" <<'PY'
import sys,struct,plistlib,pathlib
p=pathlib.Path(sys.argv[1])
with p.open('rb') as f:
 f.seek(-512,2);b=f.read(512);assert b[:4]==b'koly'
 off,size=struct.unpack_from('>QQ',b,216);assert off+size<=p.stat().st_size-512
 f.seek(off);j=plistlib.loads(f.read(size));assert len(j['resource-fork']['blkx'])>=3
 print('PASS UDIF trailer, XML block map',len(j['resource-fork']['blkx']))
PY
