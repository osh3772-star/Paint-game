#!/usr/bin/env bash
# Strips of consecutive frames for every action. Usage: Tools/ActionShots.sh <build> <tag> [quality] [only|""] [body]
cd "$(dirname "$0")/.."
P="$(cygpath -m "$PWD")"; mkdir -p QA/Action
only=(); [ -n "$4" ] && only=(-jdOnly "$4"); [ -n "$5" ] && only+=(-jdBody "$5")
rm -f QA/Action/$2-*.png
timeout 240 "$1/JellyDrift.exe" -batchmode -force-d3d11 -screen-width 1280 -screen-height 720 -screen-fullscreen 0 \
  -logFile "$P/QA/Action/$2.log" -jdRound "$P/QA/Action/$2" -jdReview action -jdQuality "${3:-1}" "${only[@]}" >/dev/null
echo "exit $?"; grep -E "RESULT|Exception|rror" "QA/Action/$2.log" | grep -v memorysetup | head -5
python - "$2" <<'PY'
import sys,glob,re
from PIL import Image
tag=sys.argv[1]; sets={}
for f in sorted(glob.glob(f'QA/Action/{tag}-*-[0-9][0-9].png')):
    sets.setdefault(re.sub(r'-\d\d\.png$','',f),[]).append(f)
for k,fs in sets.items():
    w,h=640,360; rows=(len(fs)+2)//3; s=Image.new('RGB',(w*3,h*rows))
    for i,f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),((i%3)*w,(i//3)*h))
    s.save(k+'.jpg',quality=88); print(k+'.jpg')
PY
rm -f QA/Action/$2-*-[0-9][0-9].png
