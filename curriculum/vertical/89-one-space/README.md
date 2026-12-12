# Vertical 89: one space in an rm command

Status: built 12 Dec 2026 for Sunday 13 Dec. Rendered and checked 12 Dec (`review.md`). Approved by the creator 12 Dec for Sunday 13 Dec at 8:00 AM Nepal time; the understanding check is still theirs to tick.

Bean wanted to delete three log files and typed `rm -rf * .log` instead of `rm -rf *.log`. The star on its own means everything in the folder, so 812 files went. Moose explains that the files are still on the disk with their names taken off, and Bean admits to downloading a cat video, which is being saved on top of them. One 4 MB download costs 275 files. It ends on putting `echo` in front of the command, and on what git still has.

Set: a night storeroom (`scripts/blender/one-space/storeroom.py`) with a wall of 812 pigeonholes, one per deleted file, in the order the files lie on the disk.

## Files

- `script.md`: the lines as recorded, and the facts that must stay exact.
- `runs/exfat-01.json`, `exfat-02.json`, `apfs-01.json`: from `scripts/measure-one-space.mjs`, which runs the real command inside a throwaway disk image and refuses to run anywhere else.
- `audio/`: the take, the line map, the captions, the edit map and mouth envelope.
- `scripts/blender/one-space/film.py` and `render.sh`: the film, timed to the take.
- `src/vertical/89-one-space/`: the reel, the cover, the Bilibili cover.
