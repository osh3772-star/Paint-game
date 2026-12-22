#!/usr/bin/env bash
# Player-height views of all arenas and islands. Usage: Tools/PlaceShots.sh <build folder> <tag> <quality 0|1> [m0,i3,run0...]
cd "$(dirname "$0")/.."; mkdir -p QA/Place; root="$(cygpath -m "$PWD")"
timeout 500 "$1/JellyDrift.exe" -batchmode -force-d3d11 -screen-width 1920 -screen-height 1080 -screen-fullscreen 0 \
  -logFile "$root/QA/Place/$2.log" -jdPlace "$root/QA/Place/$2" -jdQuality "$3" ${4:+-jdOnly "$4"}
grep -E '^RESULT|Exception|Shader error|NullReference' "QA/Place/$2.log" | head
