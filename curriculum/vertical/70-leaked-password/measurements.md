# Measurements

Every hash, command and output line on screen comes from `runs/leak-01.json`, made by `scripts/measure-leaked-password.mjs`. `runs/leak-02.json` is a second run; the hashes are identical because every commit has a fixed author and date. git 2.53.0, darwin arm64. A local bare repository stands in for GitHub; nothing talks to GitHub. The password is made up.

## The story, in order

| Step | What the run did | Result |
| --- | --- | --- |
| Before | Ravi and Sam's three commits | `3ad2096`, `f161513`, `5a9bb4b` |
| Her push | `git add .`, `git commit -m "add login"`, `git push`; `git status` had listed `?? .env` | `f7862bf`, `5a9bb4b..f7862bf  main -> main` |
| Sam pulls | a clone a minute later | has `f7862bf` |
| Her fix | `git rm --cached .env`, commit, push | `348a8f6`, `f7862bf..348a8f6  main -> main`; `.env` still on her disk |
| Ravi's search | `git log -p -SkM4x9-RvT2-qp7L` | finds `348a8f6 remove password` and `f7862bf add login` |
| Squash | `git reset --soft HEAD~2`, `git commit -m "add login"`, `git push --force` | `923df24` holds only `login.js`; `+ 348a8f6...923df24 main -> main (forced update)`; the password is no longer on GitHub's `main` |
| What still has it | Sam's clone; the bare repository asked for `f7862bf` by hash | both still show the password; the bare repository only drops it after `git gc --prune=now` |
| The fix | new password in `.env`, `.env` in `.gitignore`, commit, push | `fef278a`; `git status`: nothing to commit, working tree clean; `.env` still on disk; the last commit does not contain it |

## Search time

A 10,000-commit history with the password added in commit 3,000 and removed in 3,001: `git log -S` found both in a median of 117.4 ms over five runs (116.9, 117.3, 117.4, 117.7, 121.3 ms). The screen says "Searched 10,000 commits in 0.12 s"; Ravi says "in a second".

## Not measured

- GitHub keeping a force-pushed commit reachable by its hash: GitHub's documentation, in `sources.md`. The run shows the same thing on a bare repository until garbage collection.
- Toyota's figures: 296,019 email addresses, December 2017 to 15 September 2022, from Toyota's statement as reported in `sources.md`. The screen's "public for 4 years 9 months" is that span worked out.
