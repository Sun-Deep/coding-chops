# Vertical 70: I deleted the password, git still has it

Status: rendered; waiting on the creator's watch and understanding check.

Episode 7 of Days Since Last Incident. Tara pushes the team's database password to GitHub, deletes it and pushes again, and Ravi shows her it is still there: in the old commit, after a squash and a force push, and on Sam's laptop. The fix is to change the password first, then put `.env` in `.gitignore`.

## Why this one

Committing a `.env` file is the most common way a secret leaks, and almost every beginner believes deleting the file fixes it. Toyota left a key to its customer data on public GitHub for nearly five years. The commands in the episode are the ones the story needs: `git status`, `git add`, `git commit`, `git push`, `git rm --cached`, `git log -p -S`, `git reset --soft`, `git push --force` and `.gitignore`.

## Files

`script.md` holds the lines, direction and shot table. `sources.md` has Toyota and GitHub's guidance. `measurements.md` traces every hash and output line to `runs/`, made by `scripts/measure-leaked-password.mjs`. The film is `scripts/blender/leaked-password/film.py` on the set in `scripts/blender/leaked-password/desk.py`, which builds on VR68's night office. The reel is `src/vertical/70-leaked-password/`.

## State, 21 Nov 2026

Voiced, rendered and checked frame by frame. `review.md` lists what was checked and fixed. Waiting on the creator's full watch and understanding check before posting.
