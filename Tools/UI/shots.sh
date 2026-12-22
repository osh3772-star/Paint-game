#!/usr/bin/env bash
# UI screens from the built player. Usage: Tools/UI/shots.sh <build folder> <tag> <set: menus|match|results|cost|stage> [WxH] [quality 0|1] [more args]
# Pictures and log: QA/UI/<tag>/<screen>.png, QA/UI/<tag>.log
cd "$(dirname "$0")/../.."; root="$(cygpath -m "$PWD")"
build=$1; tag=$2; set=$3; size=${4:-1920x1080}; quality=${5:-1}; shift $(( $#<5 ? $# : 5 ))
mkdir -p "QA/UI/$tag"
timeout 420 "$build/JellyDrift.exe" -batchmode -force-d3d11 -screen-width "${size%x*}" -screen-height "${size#*x}" -screen-fullscreen 0 \
  -logFile "$root/QA/UI/$tag-$set.log" -jdUi "$root/QA/UI/$tag/s" -jdSet "$set" -jdSize "$size" -jdQuality "$quality" "$@" >/dev/null
grep -E '^RESULT|Exception|Shader error|NullReference' "QA/UI/$tag-$set.log" | sort | uniq -c | head
