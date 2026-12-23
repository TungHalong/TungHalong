#!/bin/bash
set -euo pipefail
RESOURCE="$(cd "$(dirname "$0")/../Resources" && pwd)"
umask 077
LOGDIR="$HOME/Library/Logs/ARMY-MEDIC-V1.9"
mkdir -p "$LOGDIR"; chmod 700 "$LOGDIR"
touch "$LOGDIR/launch.log"; chmod 600 "$LOGDIR/launch.log"
exec >> "$LOGDIR/launch.log" 2>&1
fail() {
  printf '%s\n' "$1" >&2
  /usr/bin/osascript -e 'on run argv' -e 'display dialog (item 1 of argv) buttons {"OK"} default button "OK"' -e 'end run' "$1" >/dev/null 2>&1 || :
  exit 1
}
[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || fail "Bản này yêu cầu Mac Apple Silicon."
if [[ -n "${PYTHON_ARM64:-}" ]]; then
  CANDIDATES=("$PYTHON_ARM64")
else
  CANDIDATES=(/opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3)
fi
PY=""
for p in "${CANDIDATES[@]}"; do
  if [[ -x "$p" ]] && "$p" -c 'import platform, sys, sqlite3; assert platform.machine()=="arm64" and sys.version_info >= (3,10)' 2>/dev/null; then PY="$p"; break; fi
done
[[ -n "$PY" ]] || fail "Cần Python 3.10+ ARM64 đã cài từ nguồn tin cậy."
umask 077
cd "$RESOURCE/app"
exec "$PY" app.py
