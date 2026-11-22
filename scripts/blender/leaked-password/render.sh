#!/bin/zsh
# Full VR70 film render, in chunks of 60 frames, skipping frames already on disk.
cd /Users/sandeeppokhrel/Documents/personal/coding-chops
OUT=out/vr70/office; mkdir -p $OUT
LAST=${LAST:-1432}
for ((a=${FIRST:-0}; a<=LAST; a+=60)); do
  b=$((a+59)); ((b>LAST)) && b=$LAST
  F=""
  for ((f=a; f<=b; f++)); do [[ -f $OUT/f$(printf %04d $f).png ]] || F="$F$f,"; done
  [[ -z $F ]] && continue
  OUT=$OUT FRAMES=$F /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/blender/leaked-password/film.py 2>&1 | grep -E "Saved|Error|Traceback" | tail -1
done
echo DONE $(ls $OUT | wc -l)
