#!/usr/bin/env bash
# Milliseconds of a whole frame at fixed views. Usage: Tools/PlaceBench.sh <build folder> <tag> <quality 0|1> [m0,i3...]
cd "$(dirname "$0")/.."; mkdir -p QA/Place; root="$(cygpath -m "$PWD")"
timeout 300 "$1/JellyDrift.exe" -batchmode -force-d3d11 -screen-width 1920 -screen-height 1080 -screen-fullscreen 0 \
  -logFile "$root/QA/Place/$2.log" -jdPlace "$root/QA/Place/$2" -jdQuality "$3" -jdBench 1 ${4:+-jdOnly "$4"}
grep -E '^RESULT|Exception|Shader error' "QA/Place/$2.log"
