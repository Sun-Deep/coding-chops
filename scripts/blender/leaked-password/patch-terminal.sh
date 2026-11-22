#!/bin/zsh
# Re-renders every frame that shows the terminal (446 of them, listed by
# film.py's own shot table) after it went from eight rows to seven, since the
# eighth sat below the screen. Skips frames already in out/vr70/patch-term.
cd /Users/sandeeppokhrel/Documents/personal/coding-chops
OUT=out/vr70/patch-term; mkdir -p $OUT
LIST=${LIST:-scripts/blender/leaked-password/term-frames.txt}
F=$(python3 -c "import os; print(','.join(f for f in open('$LIST').read().split(',') if not os.path.exists('$OUT/f%04d.png'%int(f))))")
[[ -n $F ]] && OUT=$OUT FRAMES=$F /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/blender/leaked-password/film.py 2>&1 | grep -E "Error|Traceback" | head -3
cp $OUT/f*.png out/vr70/office/
echo PATCHED $(ls $OUT | wc -l)
