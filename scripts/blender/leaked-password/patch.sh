#!/bin/zsh
# Re-renders the two stretches changed after the full render (the opening split,
# 135-239, and the filled-in Toyota insert, 691-868) into out/vr70/patch,
# skipping frames already there, then copies them over out/vr70/office.
cd /Users/sandeeppokhrel/Documents/personal/coding-chops
OUT=out/vr70/patch; mkdir -p $OUT
F=$(python3 -c "import os; print(','.join(str(i) for i in list(range(135,240))+list(range(691,869)) if not os.path.exists('$OUT/f%04d.png'%i)))")
[[ -n $F ]] && OUT=$OUT FRAMES=$F /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/blender/leaked-password/film.py 2>&1 | grep -E "Error|Traceback" | head -3
cp $OUT/f*.png out/vr70/office/
echo PATCHED $(ls $OUT | wc -l)
