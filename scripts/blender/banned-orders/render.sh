#!/bin/zsh
# Full VR73 film render: two Blender workers, each walking its half in chunks of
# 150 frames and skipping frames already on disk, so a stopped run resumes.
cd /Users/sandeeppokhrel/Documents/personal/coding-chops
OUT=out/vr73/office; mkdir -p $OUT
LAST=${LAST:-2302}
worker() {
  local from=$1 to=$2
  for ((a=from; a<=to; a+=150)); do
    local b=$((a+149)); ((b>to)) && b=$to
    local F=""
    for ((f=a; f<=b; f++)); do [[ -f $OUT/f$(printf %04d $f).png ]] || F="$F$f,"; done
    [[ -z $F ]] && continue
    OUT=$OUT FRAMES=$F /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/banned-orders/film.py 2>&1 | grep -E "Error|Traceback" | tail -1
  done
}
HALF=$(( (LAST + 1) / 2 ))
worker 0 $((HALF - 1)) &
worker $HALF $LAST &
wait
echo DONE $(ls $OUT | wc -l)
