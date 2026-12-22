#!/bin/bash
cd "$(dirname "$0")/.."; export JD_OUT=${1:-Builds/LookNew}
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/Run.ps1 -Task Build -Label LookNewBuild 2>&1 | grep -E "error CS|Shader error|DRIFT|Exception|rror:" | sort -u | head -20
