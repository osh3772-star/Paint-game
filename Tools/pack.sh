#!/bin/bash
# pack.sh <tag>: contact sheets of a PlaceShots run
cd "$(dirname "$0")/../QA/Place"
for m in 0 1 2 3; do ls $1-m$m-*.png >/dev/null 2>&1 && python ../../Tools/sheet.py ../$1-m$m.jpg 3 760 $1-m$m-*.png; done
for g in "0 1" "2 3" "4 5"; do set -- $1 $g; ls $1-i$2-*.png >/dev/null 2>&1 && python ../../Tools/sheet.py ../$1-i$2.jpg 3 760 $1-i$2-*.png $1-i$3-*.png; done
