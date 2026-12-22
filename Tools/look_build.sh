#!/usr/bin/env bash
# Build a review copy and capture it. Usage: Tools/look_build.sh <tag> [quality]
cd "$(dirname "$0")/.."
export JD_OUT=Builds/LookNew
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/Run.ps1 -Task Build -Label LookNewBuild 2>&1 | grep -v '^$' | tail -12
bash Tools/LookShots.sh Builds/LookNew "$1" "${2:-1}" | grep -v memorysetup
