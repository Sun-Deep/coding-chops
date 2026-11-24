# Script

Status: approved by the creator 22 Nov 2026 and recorded (take 3).

Episode 8 of Days Since Last Incident. Working title: Microsoft's own package stole my keys.

On 17 Nov 2026 a poisoned version of Microsoft's `agent-framework` went up on PyPI and stayed for 31 minutes. It added a one-line `.pth` file that Python runs every time it starts, and it sent tokens, passwords and `.env` files to an outside server. Tara installed it eleven minutes in. Nothing broke and every test passed, which is the horror. Ravi's laptop is clean because his lockfile pins the exact version and its hash.

## Why this shape

Checked against VR69 and VR70 beat by beat:

- The first line names the betrayal: Microsoft's own package is stealing from her, right now. The big name and the theft land in the first second, where the drop happens, instead of at 0:06. VR70 opened on her own mistake; here she thinks she did nothing wrong, and the episode is about how it happened and why Ravi is safe.
- A physical order in the second line: hands off the keyboard. It is the real advice, because running Python or pip again fires the hook again.
- Each line makes it worse: running anything sends it again, importing doesn't matter, it took the whole .env, CI has the deploy keys, uninstalling doesn't undo it.
- The checkable moment is the timeline: the poisoned version live from 20:35 to 21:06, her install at 20:46 inside it, Ravi's lockfile install outside the danger.
- The one-line file is the largest text in the film, so the viewer reads exactly what ran.
- It ends on the cost of the fix, as the format standard asks: pinned means the good fixes wait for you too.
- No callback joke, no deadline, no "what did you type".

## Copy for ElevenLabs

```text
Tara: Ravi, Microsoft's own Python package is stealing our secrets right now!

Ravi: Then take your hands off the keyboard, because every time Python starts, it sends them again.

Tara: But I only installed it, I never even imported it!

Ravi: It hid a one-line file that Python runs on every start, imported or not.

Tara: So it ran on my tests, and on pip itself?

Ravi: Every one, and each time it took your tokens, your passwords and your dot env file.

Tara: And the CI run I started has our deploy keys and the cloud login!

Ravi: Then those are gone too, and uninstalling won't bring back what it sent.

Tara: But it's Microsoft, how did they let this through?

Ravi: Someone got its publishing access, and the poisoned version was only up for thirty-one minutes.

Tara: I installed it eleven minutes in, so why is your laptop clean?

Ravi: My lockfile pins the exact version and its hash, so pip gave me the checked one.

Tara: So I change every secret, and pin everything the way you do?

Ravi: Yes, from a clean machine, and then update on purpose, because pinned means fixes wait for you too.
```

Each paragraph is one stem, `stem-01` to `stem-14`, in this order. 186 words, 63.6 s in the recorded take.

## How it should sound

| Stem | Who  | Direction |
| ---: | ---- | --------- |
|   01 | Tara | Panicked, fast, near shouting. |
|   02 | Ravi | Sharp and urgent, an order, then steady. |
|   03 | Tara | Defensive, pleading. |
|   04 | Ravi | Grim, reading it off the screen. |
|   05 | Tara | Realising, voice rising. |
|   06 | Ravi | Flat, the floor dropping out. |
|   07 | Tara | Horrified, the realisation lands. |
|   08 | Ravi | Quiet, heavy. |
|   09 | Tara | Disbelief, almost angry. |
|   10 | Ravi | Serious, slow on the number. |
|   11 | Tara | Stunned, then turning to him. |
|   12 | Ravi | Calm, almost gentle. |
|   13 | Tara | Shaky, breathing again. |
|   14 | Ravi | Warm, firm on the last clause. |

## On screen and in the room

The night office from VR68 to VR70, both of them at the desk, her editor and terminal on the wall screen.

- **Frame 0:** a network monitor in the corner of her screen lights up every time Python starts, and the terminal shows `python -c "print(1)"` printing 1 while the monitor fires.
- **The file:** `agent_framework_meta.pth`, one line, `import agent_framework_meta`, at the largest size in the film.
- **On the desk:** her installed packages as a shelf of small boxes. Inside one lid, a slip of paper that flips open every time Python starts, and her keys lift off a keyring and out through a mail slot. The keys are the one orange thing.
- **The timeline:** 20:35 poisoned version up, 21:06 pulled, her install marked at 20:46 inside the red window.
- **The fix:** her lockfile beside his: `agent-framework==1.26.0 --hash=sha256:...`.

## Facts that must stay exact

- 1.26.1 was uploaded at 20:35:20 UTC on 17 Nov 2026 and quarantined at 21:06:16, about 31 minutes. A second poisoned version, 1.26.2, went up 2 minutes later and lasted 8 minutes (StepSecurity).
- The `.pth` line runs on every Python start, even when the package is never imported; pip and pytest trigger it (Aikido, StepSecurity).
- It collected environment variables named like TOKEN, SECRET, PASSWORD and KEY, `.env` files, Azure, npm, git and Docker credentials, and cloud tokens, and sent them to an outside webhook (Aikido, StepSecurity).
- 1.26.0 is the last clean version. Nobody has said how the attacker got publishing access (Aikido, StepSecurity, BleepingComputer).
- Uninstalling does not undo what was sent; rotate secrets from a clean machine (Aikido, StepSecurity).

Tara, her CI run and her 20:46 install are the story. The times, versions and behaviour are from the reports.

## What gets measured

A sandbox rebuild, nothing leaving the machine: a harmless `.pth` that writes to a local log, shown firing on `python -c "print(1)"`, `pip --version` and `pytest`; a local package index standing in for PyPI, where an unpinned install takes a newly uploaded version and a hash-pinned install keeps the checked one. The run is committed with the episode.
