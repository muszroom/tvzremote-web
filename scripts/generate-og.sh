#!/bin/sh
# Generate assets/og.png (1200×630) from scripts/og.html using Chrome.
set -eu
ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
OUT="$ROOT/assets/og.png"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

"$CHROME" \
  --headless=new \
  --disable-gpu \
  --hide-scrollbars \
  --force-device-scale-factor=1 \
  --window-size=1200,630 \
  --screenshot="$TMP/og.png" \
  "file://$ROOT/scripts/og.html"

# Chrome may write a slightly larger capture; crop to 1200×630.
sips -c 630 1200 "$TMP/og.png" --out "$OUT" >/dev/null
echo "wrote $OUT"
sips -g pixelWidth -g pixelHeight "$OUT"
