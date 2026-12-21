#!/usr/bin/env bash
# Render a recording, or a window of it, to MP4 with PostHog's rasterizer.
# usage: render.sh <recording.jsonl> <out folder> [start seconds] [length seconds]
# Writes <out>/video.mp4 and <out>/rasterize.json, whose inactivity_periods map session seconds to video seconds
# (idle stretches are cut). Needs Node 24, ffmpeg with libx264 and chrome-headless-shell; the last is installed into
# ~/.cache/replay-ux-review on first use, with PostHog's rasterizer and player.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
input=$(realpath "$1"); out=$(realpath -m "$2"); start=${3:-}; length=${4:-}
mkdir -p "$out"

# PostHog's rasterizer and player are template assets on Ren's CDN, pinned by sha256 (see rasterizer/README.md).
ASSETS=${REPLAY_UX_REVIEW_ASSETS:-https://cdn.useren.ai/templates/assets/replay-ux-review}
RASTERIZE_SHA=b508c9fe743eb45d1b09749b6be7c2865fb6b6e39fea4f8b567248762313e8b9
PLAYER_SHA=dbe2f84192827ba1e99891cb9ad8d6a081f7eba3b5a84bb52fc536458e5ea4d9
tools=$HOME/.cache/replay-ux-review/rasterizer
fetch() { # name sha
  local file=$tools/$1
  if [ ! -f "$file" ] || [ "$(sha256sum "$file" | cut -d' ' -f1)" != "$2" ]; then
    mkdir -p "$tools"
    curl -fsSL --retry 3 -o "$file.part" "$ASSETS/$2/$1" || { echo "could not download $1" >&2; exit 1; }
    [ "$(sha256sum "$file.part" | cut -d' ' -f1)" = "$2" ] || { rm -f "$file.part"; echo "$1 does not match its pinned sha256" >&2; exit 1; }
    mv "$file.part" "$file"
  fi
}
fetch posthog-rasterize.cjs "$RASTERIZE_SHA"
fetch posthog-player.html "$PLAYER_SHA"
cp "$here/rasterizer/credentials.txt" "$tools/credentials.txt"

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

PLAYER_HTML_PATH=$tools/posthog-player.html PUPPETEER_EXECUTABLE_PATH=$shell FFMPEG=${FFMPEG:-$(command -v ffmpeg)} \
  DISABLE_BROWSER_SECURITY=1 RASTERIZER_USE_PROXY=false NODE_ENV=production LOG_LEVEL=error \
  node "$tools/posthog-rasterize.cjs" --input "$input" --out "$out" --options "{$options}" > "$out/render.log" 2>&1 \
  || { tail -c 1500 "$out/render.log" >&2; exit 1; }
python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); print(json.dumps({"video": sys.argv[2], "video_s": round(d["video_duration_s"],1), "truncated": d["truncated"]}))' \
  "$out/rasterize.json" "$out/video.mp4"
