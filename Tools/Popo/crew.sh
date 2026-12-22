#!/usr/bin/env bash
# Rig review of one body with contact sheets: Tools/Popo/crew.sh [body]
cd "$(dirname "$0")/../.."; b=${1:-3}; rm -f QA/Crew$b/*.png
bash Tools/Turn.sh unity powershell -NoProfile -ExecutionPolicy Bypass -Command "& Tools/Run.ps1 -Task Crew -Extra '-rigBody','$b'" 2>&1 | grep -E "error|Error|RESULT|TURN" | cut -c1-300 | tail -12
grep -E "^STEP|^SLOPE|^RESULT|^FLEX" QA/Crew.log | awk '{print}' | sort -u | grep -v "clipped=0" | grep -v "^SLOPE" ; python Tools/Popo/crew.py $b
