#!/bin/sh
# Build the review player and capture UI screens. Usage: sh Tools/SkinShots.sh <Tag> <review 6|7>
cd "$(dirname "$0")/.." || exit 1
TAG=${1:-Skin}; MODE=${2:-6}
JD_OUT=Builds/SkinQA "/c/Program Files/Unity/Hub/Editor/6000.3.29f1/Editor/Unity.exe" -batchmode -projectPath "$(cygpath -w "$PWD")" -buildTarget Win64 -logFile "$(cygpath -w "$PWD")\\QA\\$TAG-build.log" -executeMethod Workshop.Build -quit
grep -E "error CS|UISKIN|DRIFT OK" "QA/$TAG-build.log" | head -6
grep -q "DRIFT OK" "QA/$TAG-build.log" || exit 1
mkdir -p "QA/$TAG"; W="$(cygpath -w "$PWD")"
timeout 300 Builds/SkinQA/JellyDrift.exe -batchmode -force-d3d11 -screen-width 1920 -screen-height 1080 -screen-fullscreen 0 -logFile "$W\\QA\\$TAG.log" -jdRound "$W\\QA\\$TAG\\s" -jdReview "$MODE" $3 > /dev/null
grep -E "RESULT|Exception" "QA/$TAG.log" | head -5
