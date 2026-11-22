# Script

Status: approved by the creator 20 Nov 2026 and recorded.

Episode 7 of Days Since Last Incident. Working title: I deleted the password. Git still has it.

Tara sees she has pushed the team's database password to GitHub, panics, takes it out in a second commit and pushes again, sure that fixes it. Every line from Ravi shows her it is still there, until the only real fix: change the password, then make sure git never offers the file again. Every command in the episode is one the story needs at that moment, and each one is drawn as the commit graph changing.

## Why this shape

Checked against VR68 and VR69 beat by beat:

- VR68 was a story Ravi told; VR69 opened on Tara's frustration and had her push back three times. Here the first second is the panic itself: she has just seen the password go up, and in the same breath she makes the rushed fix most people would make. The viewer can already see on the graph that it did not work.
- No deadline joke at the end (VR69 had "nine minutes"), no "your game just loaded" (VR68), no personal reveal (VR67). It ends on the question every beginner has about `.gitignore`: does it delete my file? No, the file stays and only git stops seeing it.
- Written the way two people at the same desk talk while one of them is panicking: she asks, interrupts herself, says "wait" and "okay"; he answers short and plain. Every line is still a whole thought, not the clipped fragments turned down for VR64.
- The checkable moment is `git log -p -S` printing the "deleted" password from the old commit, at the largest size in the film.
- The failed fix is what people actually do: squash the two commits into one without the file and force push. The graph shows main moving and the old commit still existing.
- The real incident is Toyota's, said once, with its own numbers credited on screen. It is the stakes, not the plot.

## Copy for ElevenLabs

```text
Tara: Ravi, I just pushed the database password to GitHub! I deleted it, so we're fine, right?

Ravi: No, deleting it just made a new commit, and the old one still has it.

Tara: Who's going to dig through old commits for one line?

Ravi: Nobody has to dig, one command finds it in a second, look.

Tara: Okay, then I'll squash them and force push, so it's really gone.

Ravi: It's off main, but Sam pulled this morning, so his laptop still has it.

Tara: Wait, so anyone who saw it can get into our database right now?

Ravi: Yeah, a Toyota key like that sat on GitHub for almost five years, with nearly three hundred thousand emails behind it.

Tara: Oh no, so what do I do?

Ravi: Change the password right now, then every copy out there is useless.

Tara: Done, so how do I stop this from happening again?

Ravi: Put dot env in your gitignore, and git acts like the file isn't there.

Tara: But my app needs that file, is it still on my laptop?

Ravi: Yep, it stays right there, it just never goes to GitHub again.
```

Each paragraph is one stem, `stem-01` to `stem-14`, in this order. 179 words, which at VR69's pace is about 60 seconds; if the take runs long, tighten the gaps before cutting words.

## How it should sound

| Stem | Who  | Direction |
| ---: | ---- | --------- |
|   01 | Tara | Panicked, fast, typing while she talks. |
|   02 | Ravi | Quiet, not unkind. |
|   03 | Tara | Grasping, wants it to be fine. |
|   04 | Ravi | Matter-of-fact, already typing. |
|   05 | Tara | Rushed, trying to fix it properly this time. |
|   06 | Ravi | Grim. |
|   07 | Tara | Scared now. |
|   08 | Ravi | Serious, slow on the numbers. |
|   09 | Tara | Close to tears, small voice. |
|   10 | Ravi | Firm, calm. |
|   11 | Tara | Breathing again, wants to learn. |
|   12 | Ravi | Teaching. |
|   13 | Tara | Worried she broke something else. |
|   14 | Ravi | Warm, reassuring. |

## The commands, in story order

| When | On screen | What the graph does |
| --- | --- | --- |
| Frame 0 | The terminal already shows `git status` listing `.env`, `git add .`, `git commit -m "add login"` and `git push` done; `.env` with the password is open in the editor. During the line she types `git rm --cached .env`, `git commit -m "remove password"`, `git push` | The first commit lands on `origin/main` with `.env` lit in the accent. Her second commit stacks on top of it while she talks, and `origin/main` catches up. |
| Stem 02 | | The camera finds the first commit; its file list still shows `.env`. |
| Stem 04 | `git log -p -S` with the password | The search walks back through the commits and stops on the first one; the password line prints at the largest size in the film. |
| Stem 05 | `git reset --soft HEAD~2`, `git commit -m "add login"`, `git push --force` | The two commits fold into one new commit without `.env`; `main` and `origin/main` jump to it. The old commits stay, greyed, hanging off the graph with no branch pointing at them. |
| Stem 06 | | Sam's copy appears beside it: the same old graph, `.env` still lit. |
| Stem 08 | Toyota's numbers, credited | The graph steps back. 296,019 emails, December 2017 to September 2022. |
| Stem 10 | The password changes in `.env` | The old password in every lit `.env` greys out: still there, opens nothing. |
| Stem 12 | `.env` added to `.gitignore` and committed; `git status`: nothing to commit, working tree clean | `.env` drops out of what git sees. |
| Stem 13 | `ls`: `.env` is still in the folder, open in the editor with the new password | |
| Stem 14 | `git push`; the new commit on `origin/main` has no `.env` in it | The last push goes up without the file. |

Nine commands: `git status`, `git add`, `git commit`, `git push`, `git rm --cached`, `git log -p -S`, `git reset --soft`, `git push --force`, and `.gitignore`.

## On screen and in the room

Tara and Ravi at the desk in the night office, both in frame, as in VR67 to VR69. What changes is that git is drawn as git:

- **The editor and terminal:** a large monitor with a code editor of our own design (no product's look or logo). `.env` is open in a tab with `DB_PASSWORD=` and a made-up value. The terminal sits under it and shows every command at a size readable on a phone.
- **The commit graph, in 3D:** built in the room between them and the screen, at their eye level. Each commit is a node holding a small stack of its files; `main`, `HEAD` and `origin/main` are labelled markers that slide between nodes. A force push moves the markers and leaves the old nodes behind, greyed, with nothing pointing at them.
- **Sam's copy:** Sam is never on screen. His clone is a second, identical graph on his empty desk across the room, still showing the old commits.
- **One accent:** the orange is the password, wherever it exists. When it is changed, every copy greys out.

## What gets measured

`scripts/measure-leaked-password.sh` will build the repository with fixed names and dates, so every hash on screen is reproducible, and commit the run in `runs/`:

- The two commits, and `git log -p -S` finding the password in the first after the second removed it.
- `git reset --soft HEAD~2`, the new commit and `git push --force` to a local bare repository standing in for GitHub.
- A clone made before the force push still holding the old commit and the password.
- The bare repository still serving the old commit by its hash after the force push, until `git gc --prune=now`. GitHub's own behaviour is credited to its documentation, not measured.
- `git rm --cached`, `.gitignore`, and `git status` reporting a clean tree with `.env` still on disk.

The password is made up. Toyota's 296,019 and the December 2017 to September 2022 window are Toyota's, credited on screen.
