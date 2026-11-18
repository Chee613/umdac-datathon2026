#!/usr/bin/env bash
# Export the v2 deck and dashboard to PDF with headless Chrome (or Edge). Run from the repo root.
B="${BROWSER_EXE:-/c/Program Files/Google/Chrome/Application/chrome.exe}"
[ -x "$B" ] || B="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
ROOT="$(cd "$(dirname "$0")/.." && pwd -W 2>/dev/null || pwd)"
mkdir -p submission
for f in ${@:-deck dashboard}; do
  out="DDoS2.0_SlideDeck_v3.pdf"; [ "$f" = dashboard ] && out="DDoS2.0_Dashboard_v3.pdf"
  "$B" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=10000 \
    --print-to-pdf="$ROOT/submission/$out" "file:///$ROOT/v3/$f.html" 2>/dev/null
  echo "wrote submission/$out"
done
