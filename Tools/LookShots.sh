#!/usr/bin/env bash
# Fixed views of all four arenas. Usage: Tools/LookShots.sh <build folder> <tag> <quality 0|1> [team colours 0..4]
# Pictures and log: QA/Look/<tag>-m<arena>-<view>.png
cd "$(dirname "$0")/.."; mkdir -p QA/Look; root="$(cygpath -m "$PWD")"
timeout 280 "$1/JellyDrift.exe" -batchmode -force-d3d11 -screen-width 1920 -screen-height 1080 -screen-fullscreen 0 \
  -logFile "$root/QA/Look/$2.log" -jdRound "$root/QA/Look/$2" -jdReview look -jdQuality "$3" -jdInk "${4:-0}"
grep -E '^RESULT|Exception|Shader error|NullReference' "QA/Look/$2.log" | head
