#!/usr/bin/env bash
# Render a recording, or a window of it, to MP4 with PostHog's rasterizer.
# usage: render.sh <recording.jsonl> <out folder> [start seconds] [length seconds]
# Writes <out>/video.mp4 and <out>/rasterize.json, whose inactivity_periods map session seconds to video seconds
# (idle stretches are cut). Needs Node 24, ffmpeg with libx264 and chrome-headless-shell; the last is installed into
# ~/.cache/replay-ux-review on first use.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
input=$(realpath "$1"); out=$(realpath -m "$2"); start=${3:-}; length=${4:-}
mkdir -p "$out"

shell=${CHROME_HEADLESS_SHELL:-}
if [ -z "$shell" ]; then
  cache=$HOME/.cache/replay-ux-review
  shell=$(find "$cache" "$HOME/.cache/puppeteer" "$HOME/.agent-browser" -type f -name chrome-headless-shell 2>/dev/null | head -1 || true)
  if [ -z "$shell" ]; then
    mkdir -p "$cache"
    (cd "$cache" && npx --yes @puppeteer/browsers@2 install chrome-headless-shell@stable --path "$cache" >&2)
    shell=$(find "$cache" -type f -name chrome-headless-shell | head -1)
  fi
fi
[ -x "$shell" ] || { echo "chrome-headless-shell not found" >&2; exit 1; }

options='"playback_speed":1,"recording_fps":3,"show_metadata_footer":true,"mouse_tail":false'
[ -n "$start" ] && options="$options,\"start_offset_s\":$start"
[ -n "$length" ] && options="$options,\"trim\":$length"

PLAYER_HTML_PATH=$here/rasterizer/player.html PUPPETEER_EXECUTABLE_PATH=$shell FFMPEG=${FFMPEG:-$(command -v ffmpeg)} \
  DISABLE_BROWSER_SECURITY=1 RASTERIZER_USE_PROXY=false NODE_ENV=production LOG_LEVEL=error \
  node "$here/rasterizer/rasterize.cjs" --input "$input" --out "$out" --options "{$options}" > "$out/render.log" 2>&1 \
  || { tail -c 1500 "$out/render.log" >&2; exit 1; }
python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); print(json.dumps({"video": sys.argv[2], "video_s": round(d["video_duration_s"],1), "truncated": d["truncated"]}))' \
  "$out/rasterize.json" "$out/video.mp4"
