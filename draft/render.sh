#!/usr/bin/env bash
# ./render.sh costafot.json   draws every card in cards/ to out/*.png (2400x1350)
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p out
{ printf 'const D='; cat "$1"; } > out/data.js
for f in cards/*.html; do n=$(basename "$f" .html); p=$(mktemp -d)
  { chromium --headless=new --user-data-dir="$p" --hide-scrollbars --allow-file-access-from-files --force-device-scale-factor=2 --window-size=1200,675 --virtual-time-budget=6000 --screenshot="$PWD/out/$n.png" "file://$PWD/$f" >/dev/null 2>&1; rm -rf "$p"; } &
done; wait; ls -la out/*.png
