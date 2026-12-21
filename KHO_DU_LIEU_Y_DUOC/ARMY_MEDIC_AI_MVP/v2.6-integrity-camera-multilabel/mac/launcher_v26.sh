#!/bin/bash
# V2.6: system tools only at bootstrap; bundled arm64 Python; no downloads.
set -euo pipefail
umask 077
RES="$(cd "$(dirname "$0")/../Resources" && pwd -P)"
fail() {
  /usr/bin/osascript -e 'on run argv' -e 'display dialog (item 1 of argv) buttons {"OK"} default button "OK" with title "ARMY MEDIC AI V2.6"' -e 'end run' "$1" >/dev/null 2>&1 || :
  exit 1
}
[[ "$(/usr/bin/uname -s)" == Darwin && "$(/usr/bin/uname -m)" == arm64 ]] || fail "Bản này cần Mac Apple Silicon."
[[ -r "$RES/payload.tar.gz" && -r "$RES/payload.sha256" ]] || fail "Thiếu thư viện đi kèm. Hãy kiểm tra bộ cài."
SHA="$(cat "$RES/payload.sha256")"
[[ "$SHA" =~ ^[0-9a-f]{64}$ ]] || fail "Mã kiểm tra bộ cài không hợp lệ."
ACTUAL="$(/usr/bin/shasum -a 256 "$RES/payload.tar.gz" | /usr/bin/awk '{print $1}')"
[[ "$ACTUAL" == "$SHA" ]] || fail "Bộ cài bị hỏng hoặc thay đổi; không khởi chạy."
BASE="$HOME/Library/Caches/vn.halong.armymedic.v26"
[[ ! -L "$BASE" ]] || fail "Thư mục bộ nhớ đệm không hợp lệ."
/bin/mkdir -p "$BASE"; /bin/chmod 700 "$BASE"
CACHE="$BASE/$SHA"
LOCK="$BASE/$SHA.lock"
STAGE=""
locked=0
cleanup() {
  [[ -z "$STAGE" || ! -d "$STAGE" ]] || /bin/rm -rf -- "$STAGE"
  [[ "$locked" == 0 ]] || /bin/rmdir "$LOCK" 2>/dev/null || :
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
if [[ ! -f "$CACHE/.ready" ]]; then
  for ((i=0;i<120;i++)); do
    if /bin/mkdir "$LOCK" 2>/dev/null; then locked=1; break; fi
    [[ ! -f "$CACHE/.ready" ]] || break
    /bin/sleep 1
  done
  if [[ ! -f "$CACHE/.ready" ]]; then
    [[ "$locked" == 1 ]] || fail "Đang giải nén hoặc giải nén trước đó bị gián đoạn. Hãy liên hệ quản trị viên (không xóa thư mục dữ liệu)."
    [[ ! -e "$CACHE" && ! -L "$CACHE" ]] || fail "Bộ nhớ đệm không đầy đủ; không ghi đè tự động."
    STAGE="$(/usr/bin/mktemp -d "$BASE/.stage.XXXXXXXX")"
    /usr/bin/tar -xzf "$RES/payload.tar.gz" -C "$STAGE" || fail "Không thể giải nén gói ngoại tuyến."
    [[ -x "$STAGE/runtime/python/bin/python3.12" && -r "$STAGE/app/desktop_v26.py" && -r "$STAGE/seed/seed.sqlite" ]] || fail "Thành phần chạy không đầy đủ."
    printf '%s\n' "$SHA" > "$STAGE/.ready"
    /bin/mv "$STAGE" "$CACHE"; STAGE=""
  fi
fi
[[ ! -L "$CACHE" && "$(cat "$CACHE/.ready")" == "$SHA" ]] || fail "Bộ nhớ đệm không hợp lệ."
PY="$CACHE/runtime/python/bin/python3.12"
[[ -x "$PY" ]] || fail "Không tìm thấy Python ARM64 đóng gói."
# Ignore user config, pip and environment overrides; bundled stdlib/SQLite.
unset PYTHONHOME PYTHONPATH PYTHONSTARTUP PYTHONUSERBASE
"$PY" -I -B -c 'import platform,sqlite3,sys,ssl,fcntl; assert platform.machine()=="arm64" and sys.version_info[:3]==(3,12,16); assert sqlite3.connect(":memory:").execute("select 42").fetchone()[0]==42' || fail "Thư viện Python ARM64 không chạy trên máy này."
cleanup; trap - EXIT
exec "$PY" -I -B "$CACHE/app/desktop_v26.py"
