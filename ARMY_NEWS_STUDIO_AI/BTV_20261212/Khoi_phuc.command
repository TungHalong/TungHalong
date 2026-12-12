#!/bin/bash
set -eu
cd "$(dirname "$0")"
key="$HOME/Downloads/Khoa_BTV_20261212.txt"
if [ ! -f "$key" ]; then
    key=$(osascript -e 'POSIX path of (choose file with prompt "Chọn Khoa_BTV_20261212.txt")')
fi
python3 khoi_phuc.py --key "$key" --out "$HOME/BTV_20261212"
