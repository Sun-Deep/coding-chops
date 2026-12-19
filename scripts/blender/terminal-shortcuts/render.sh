#!/bin/zsh
# VR95 film: workers walk the frames in chunks and skip what is on disk. Two
# Blenders on the GPU at once have quit without writing a frame, so the loop
# goes round again until every frame is there.
# Usage: OUT=/abs/dir WORKERS=1 [ENGINE=CYCLES SAMPLES=96 | FAST=1 TAA=8 RESOLUTION=50] render.sh
cd "$(dirname $0)/../../.."
export OUT; mkdir -p $OUT
LAST=${LAST:-419}; N=${WORKERS:-1}; CHUNK=${CHUNK:-70}
one() {
  local F=""
  for ((f=$1; f<=$LAST; f+=N)); do [[ -s $OUT/f$(printf %04d $f).jpg ]] || F="$F$f,"; done
  [[ -z $F ]] && return
  F=$(echo $F | cut -d, -f1-$CHUNK)
  FRAMES=$F /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/terminal-shortcuts/film.py 2>&1 | grep -E "Error|Traceback" | grep -v "Not freed" | tail -1
}
for try in {1..60}; do
  have=$(ls $OUT | grep -c '^f.*jpg$')
  [[ $have -ge $((LAST + 1)) ]] && break
  for ((w=0; w<N; w++)); do one $w & done
  wait
done
echo "FRAMES $(ls $OUT | grep -c '^f.*jpg$') of $((LAST + 1)) $(date)"
