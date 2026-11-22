# Understanding check

The creator gate. Answer each without the notes, the script or the render. Ticked only by the creator.

- [ ] Say why deleting `.env` and pushing again leaves the password on GitHub, in terms of what a commit is.
- [ ] Say what `git log -p -S` searches, and why it found both the commit that added the password and the one that removed it.
- [ ] Say what `git reset --soft HEAD~2` plus a new commit does to the two commits, and what `git push --force` changes on GitHub and what it does not.
- [ ] Say why Sam's laptop still has the old commit after the force push, and what would have to happen for it to go.
- [ ] Say why changing the password comes first, before any history rewrite.
- [ ] Say what `.gitignore` does to a file that is not tracked, why it does nothing to a file that is, and why `.env` stays on her laptop.
