# Learning notes

A branch on the server is only a name pointing at one commit. `git push --force` moves that name to whatever commit you send, without checking what it pointed at before. Pip sends Monday plus her fix, so main now points at `6dfa5f9`, and the 47 commits after Monday are no longer reachable from it. The push prints both ends of the move: `7e70522...6dfa5f9`, old then new.

Nothing is deleted. The server keeps the 47 commits as objects until garbage collection, and every laptop that pulled them still has them. What is lost is the name pointing at them.

Pip cannot point main back by herself. `git push origin 7e70522:main` sends a commit from her own repository, and hers stops at Monday. Knowing a hash is not the same as having the commit. The error, `src refspec 7e70522 does not match any`, means her laptop has nothing by that name.

A teammate's next pull fetches first. The fetch is harmless: it moves `origin/main` and keeps the old position in the reflog. What happens next depends on the pull setting. With none set, git 2.53 refuses because the branches have diverged. With merge, it merges and keeps everything. With fast-forward only, it refuses. With rebase, git uses the fork point, read from the reflog of `origin/main`, to decide which local commits are his own. All 47 were part of the old upstream, so it treats them as already upstream, replays nothing, and moves his main to Pip's commit. It prints success. The commits are still in his own reflog.

Bao pulled on Friday morning, so his main is `7e70522`, the hash Pip's push printed. Pushing that commit back to main with force restores the 47 and drops Pip's fix, which she then rebases and pushes normally.

`--force-with-lease` sends the value Pip last saw for main along with the push, and the server refuses if main has moved since. Pip last fetched on Monday, so it refuses. The lease is only as good as that last fetch: an editor that fetches in the background updates it without Pip seeing anything, and then the lease passes. `--force-if-includes` adds a check that the remote's tip is in her own branch's history, which catches that case. A protected main branch on GitHub blocks force pushes outright.
