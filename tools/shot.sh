#!/bin/sh
# Headless screenshot of a page of the local site with LibreWolf (flatpak).
#   tools/shot.sh PATH OUT.png [WIDTH] [HEIGHT] [TIMEOUT]
#   tools/shot.sh 'index.html?still' /tmp/x/home.png 1200 800
#   tools/shot.sh 'tools/tests/errors.html' /tmp/x/errors.png 1200 900 240
# ?still on any page freezes animations (dots placed, no motion). ?theme=dark forces dark mode.
# Headless screenshots never scroll: a #hash shows the top of the page. Very tall shots can draw
# black squares behind slider thumbs (capture artefact, not real).
# Never `pkill -f` with a pattern that matches your own shell; this script kills only what it started.
ROOT=$(cd "$(dirname "$0")/.." && pwd); PORT=4179
OUT=$(realpath -m "$2"); D=$(dirname "$OUT"); mkdir -p "$D"
python3 "$ROOT/tools/serve.py" $PORT & SRV=$!
sleep 1
PROF=$(mktemp -d)
timeout -k 5 "${5:-60}" flatpak run --filesystem="$D" --filesystem="$PROF" io.gitlab.librewolf-community --headless --no-remote \
  --profile "$PROF" --window-size="${3:-1200},${4:-800}" --screenshot "$OUT" "http://127.0.0.1:$PORT/$1" >/dev/null 2>&1 </dev/null
kill $SRV; rm -rf "$PROF"
ls -la "$OUT"
