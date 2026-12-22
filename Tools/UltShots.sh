#!/usr/bin/env bash
# Strips of every ultimate, thrown skill and perk with painted cells and damage.
# Usage: Tools/UltShots.sh <build> <tag> [quality] [only|""] [body] [side]
cd "$(dirname "$0")/.."
P="$(cygpath -m "$PWD")"; mkdir -p QA/Ults
only=(); [ -n "$4" ] && only=(-jdOnly "$4"); [ -n "$5" ] && only+=(-jdBody "$5"); [ -n "$6" ] && only+=(-jdSide "$6")
timeout 280 "$1/JellyDrift.exe" -batchmode -force-d3d11 -screen-width 1280 -screen-height 720 -screen-fullscreen 0 \
  -logFile "$P/QA/Ults/$2.log" -jdRound "$P/QA/Ults/$2" -jdReview ults -jdQuality "${3:-1}" "${only[@]}" >/dev/null
echo "exit $?"; grep -E "RESULT|Exception|rror" "QA/Ults/$2.log" | grep -v memorysetup | head -40
python - "$2" <<'PY'
import sys,glob,re,os
from PIL import Image
tag=sys.argv[1]; sets={}
for f in sorted(glob.glob(f'QA/Ults/{tag}-*-[0-9][0-9].png')):
    sets.setdefault(re.sub(r'-\d\d\.png$','',f),[]).append(f)
for k,fs in sets.items():
    w,h=480,270; cols=4; rows=(len(fs)+cols-1)//cols; s=Image.new('RGB',(w*cols,h*rows))
    for i,f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
    s.save(k+'.jpg',quality=88); print(k+'.jpg',len(fs))
    if not os.environ.get("KEEP"): [os.remove(f) for f in fs]
PY
