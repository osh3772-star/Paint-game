#!/usr/bin/env bash
# 8 pilots, full effects, offscreen 1080p with a GPU fence. Usage: Tools/Storm.sh <build folder> <tag> <quality 0|1> [runs] [seconds]
cd "$(dirname "$0")/.."; mkdir -p QA/Look; root="$(cygpath -m "$PWD")"
timeout 400 "$1/JellyDrift.exe" -batchmode -force-d3d11 -screen-width 1920 -screen-height 1080 -screen-fullscreen 0 \
  -logFile "$root/QA/Look/$2.log" -jdStress 1 -jdRound "$root/QA/Look/$2" -jdQuality "$3" -jdRuns "${4:-3}" -jdSpan "${5:-10}" >/dev/null
grep -E '^RESULT|Exception|Shader error|sample invalid' "QA/Look/$2.log" | cut -c1-260
