# Sources

- [git push](https://git-scm.com/docs/git-push). The output format `+ old...new` for a forced update, `--force-with-lease`, and `--force-if-includes`, including the warning that a background fetch makes a lease pass.
- [git pull](https://git-scm.com/docs/git-pull) and [git rebase, --fork-point](https://git-scm.com/docs/git-rebase#Documentation/git-rebase.txt---fork-point). Why `pull.rebase=true` drops commits the old upstream already had.
- [git config, pull.rebase and pull.ff](https://git-scm.com/docs/git-config#Documentation/git-config.txt-pullrebase).
- [GitHub, about protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches). Force pushes to a protected branch are blocked by default.
- `scripts/measure-force-push.mjs` and `runs/`, measured here.
