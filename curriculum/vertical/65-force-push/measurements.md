# Measurements

From `scripts/measure-force-push.mjs` on git 2.53.0. A bare repository stands in for GitHub. Five teammates, Bao, Jun, Ana, Leo and Mei, push 47 commits between Monday 2 Nov 2026 at 09:00 and Friday at 08:00. Bao, Jun and Ana pull at 09:00 on Friday. Pip, who last pulled on Monday, commits one fix on Friday evening. Every author and date is fixed, so the hashes are the same on any machine. Runs 01 and 02 in `runs/` are identical apart from the run number.

| Claim in the script                                  | Run                                                                    |
| ---------------------------------------------------- | ---------------------------------------------------------------------- |
| "it kept rejecting my push"                          | `! [rejected] main -> main (fetch first)`                              |
| What the force push printed                          | `+ 7e70522...6dfa5f9 main -> main (forced update)`                     |
| "a whole week of work for five people"               | 47 commits by 5 people on main before                                  |
| Commits from that week on main after                 | 0                                                                      |
| "it says that commit doesn't exist"                  | `error: src refspec 7e70522 does not match any`                        |
| Commits from that week on Pip's laptop               | 0                                                                      |
| The server still holds `7e70522`                     | yes                                                                    |
| Jun's pull with `pull.rebase=true`                   | `Successfully rebased and updated refs/heads/main.`                    |
| "his whole week is gone from his main"               | 0 of 47 on his main, all still in his reflog                           |
| Jun's pull with no pull setting                      | `fatal: Need to specify how to reconcile divergent branches.`, 47 kept |
| Jun's pull with `pull.rebase=false`                  | merges, 47 kept                                                        |
| Jun's pull with `pull.ff=only`                       | `fatal: Not possible to fast-forward, aborting.`, 47 kept              |
| "I pulled at nine this morning", Bao's HEAD          | `7e70522`, the printed old hash                                        |
| The rescue                                           | `git push --force origin 7e70522:main`                                 |
| What the rescue printed                              | `+ 6dfa5f9...7e70522 7e70522 -> main (forced update)`                  |
| "all forty-seven commits are back on main"           | 47 on main                                                             |
| "when Jun pulls again, he gets every one of them"    | `Successfully rebased`, 47 on his main                                 |
| Ana's pull after the rescue                          | `Already up to date.`, 47 kept                                         |
| "your fix is off main now"                           | Pip's fix not on main                                                  |
| `--force-with-lease` the same evening                | `! [rejected] main -> main (stale info)`, 47 kept                      |
| Lease after a background fetch                       | accepted, 0 left on main                                               |
| `--force-with-lease --force-if-includes` after fetch | `! [rejected] main -> main (remote ref updated since checkout)`        |

## Limits

- A local bare repository, not GitHub. GitHub accepts the same push protocol and prints the same lines. A branch protection rule that blocks force pushes to main would have stopped the whole incident, and the caption should say so.
- If nobody had the commits, GitHub still holds an unreachable commit for some time and its API can point a branch back at it by hash. That is not measured here, so it stays out of the dialogue.
- "Gone from his main" is true for `pull.rebase=true`, which uses the fork point from the reflog of `origin/main` and so treats the 47 commits as already upstream. They stay in his reflog, so this is recoverable, not permanent loss.
- The team's 47 commits come from one scripted clone pushing in turn. That is enough for what is measured: which machines hold which commits.
- The lease is only as fresh as the last fetch. Editors that fetch in the background defeat it, which the run shows, and `--force-if-includes` (git 2.30 and later) is the fix.
