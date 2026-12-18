#!/bin/zsh
# Cuts the score to the reel: out for Pip's "And the twelve pizzas?" (43.95 to
# 45.84), then back in 1.25 s late so the closing button lands after the last
# word. High-passed, with a dip at 2.2 kHz to leave room for the voices.
cd "$(dirname $0)/../../../../.."
ffmpeg -loglevel error -y -i curriculum/vertical/94-list-copy/audio/score/score-1.mp3 -filter_complex "
[0:a]highpass=f=90,equalizer=f=2200:t=o:w=1.5:g=-4,asplit=2[x][y];
[x]atrim=0:44.05,afade=t=out:st=43.87:d=0.18[a];
[y]atrim=start=44.59,asetpts=PTS-STARTPTS,afade=t=in:d=0.06,adelay=45840:all=1[b];
[a][b]amix=inputs=2:duration=longest:normalize=0,atrim=0:50.5,asetpts=PTS-STARTPTS" -ar 48000 -b:a 192k public/vr94/score.mp3
