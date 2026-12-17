#!/bin/zsh
# VR93 film render: three Blender workers, each walking its third in chunks of
# 400 frames and skipping frames already on disk, so a stopped run resumes.
cd /Users/sandeeppokhrel/Documents/personal/coding-chops
OUT=out/vr93/film; mkdir -p $OUT
LAST=${LAST:-4906}
worker() {
  local from=$1 to=$2
  for ((a=from; a<=to; a+=400)); do
    local b=$((a+399)); ((b>to)) && b=$to
    local F=""
    for ((f=a; f<=b; f++)); do [[ -f $OUT/f$(printf %04d $f).jpg ]] || F="$F$f,"; done
    [[ -z $F ]] && continue
    OUT=$OUT FRAMES=$F /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/knight-capital/film.py 2>&1 | grep -E "Error|Traceback" | tail -1
  done
}
THIRD=$(( (LAST + 1) / 3 ))
worker 0 $((THIRD - 1)) &
worker $THIRD $((2 * THIRD - 1)) &
worker $((2 * THIRD)) $LAST &
wait
echo DONE $(ls $OUT | wc -l)
