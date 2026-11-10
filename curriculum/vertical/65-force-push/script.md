# Script

Status: recorded and built

Third draft of episode 2 of Days Since Last Incident. The first draft had a weak hook and no drama. The second fixed that and ran about 88 seconds; the creator's cap is one minute. This draft was recorded as one take of 60.6 seconds. `understanding-check.md` is still open.

Cast: Pip, the hamster junior, and Bao, the capybara senior who never leaves his hot tub. Working names. Jun and Ana are teammates who are never on screen; they exist as chat pings.

## Shape

A race that gets worse four times, then a save:

1. **The secret.** The first line has the disaster and a fuse in it: five people lost their week and they don't know yet.
2. **The hope, then the wall.** By about 0:06, where VR64 lost the most viewers, Pip has tried the obvious fix on screen and hit a real error.
3. **The trap.** Telling the team is the dangerous move.
4. **Too late.** Jun already pulled, and Ana is next.
5. **The save.** Bao still has the week because he has not left the bath since nine. Pip reads the hash aloud and the viewer can check it against the screen.

The cut from the second draft kept every one of those beats and took words out of the lines. What went: Pip's relief line, "git tells them it went fine", Jun getting his week back on his next pull, and "put it back without the force".

## Copy for ElevenLabs

```text
Pip: [whispers] Bao, I just deleted a whole week of work for five people, and none of them know yet.

Bao: Okay, what did you type?

Pip: Git push force, but it printed the old hash, so I'll push it back before anyone notices.

Pip: It says that commit doesn't exist, but it's right there on the screen.

Bao: Because you haven't pulled since Monday, you only have its name, not the commit.

Pip: Then I'll ask the team to push it back.

Bao: Don't, because they'll pull first, and with rebase on, git rewrites their copy to match yours.

Pip: [whispers] It's too late, Jun already pulled, his week is gone from his main, and Ana's next.

Bao: Tell Ana to stop, because I pulled at nine and haven't left this bath since. Read me the hash.

Pip: Seven, e, seven, zero, five, two, two.

Bao: That's exactly where I am. There, all forty-seven are back, minus your fix.

Bao: Next time, use force with lease, because it refuses if anyone pushed since you last fetched.

Pip: Why are you changing the sign? Nobody lost anything.

Bao: My bath went cold.
```

Each paragraph is one stem, `stem-01` to `stem-14`, in this order. 176 words. VR64 ran 251 words in 79.5 seconds including the gaps between lines, so this lands near 56 seconds, with room for the beat before the last line. If the take comes back over 60 seconds, tighten the gaps before cutting words.

Both voices are new. Bao is slow, deep and completely calm. Pip is light and quick.

Whisper fixes go in `audio/caption-corrections.json`: "git push --force", "--force-with-lease", "main", "pull" where it hears "pool", and stem 10 as `7e70522`.

## On screen at frame 0

Headline: `git push --force`. Under it the room is already running: Pip frozen on the books, the screen holding `+ 7e70522...6dfa5f9 main -> main (forced update)`, the sign at 1, and steam coming off Bao, eyes half shut and calm.

## How it should sound

| Stem | Who | Direction                                                                                    |
| ---: | --- | -------------------------------------------------------------------------------------------- |
|   01 | Pip | A whisper trying very hard to stay calm, and failing on "five people".                       |
|   02 | Bao | Flat, from the bath, eyes half open. Word for word the ritual line.                          |
|   03 | Pip | Fast, and relieved by the end, because she thinks she has it.                                |
|   04 | Pip | Confused, almost angry at the screen.                                                        |
|   05 | Bao | Patient, eyes half open and on her.                                                          |
|   06 | Pip | Brightening, she thinks this is a plan.                                                      |
|   07 | Bao | Quick. His eyes snap fully open on "Don't".                                                  |
|   08 | Pip | Very small, after a chat ping. The fear from stem 01 is back, bigger.                        |
|   09 | Bao | The only time he hurries. Water moves before the first word. "Read me the hash" is an order. |
|   10 | Pip | Slow and careful, one character at a time, like reading a code off a bomb.                   |
|   11 | Bao | A beat of typing, then calm again.                                                           |
|   12 | Bao | Dry and slower. He has given this advice before.                                             |
|   13 | Pip | Puzzled and a little proud.                                                                  |
|   14 | Bao | Deadpan, nothing after the last word.                                                        |

Delete a tag if your model reads it aloud.

## What is true here, and how far

Every factual line traces to `runs/` through `measurements.md`.

- "Five people": the run's team is Bao, Jun, Ana, Leo and Mei, 47 commits between Monday 09:00 and Friday 08:00.
- Stem 07 carries a condition, "with rebase on". Keep it. With no pull setting git 2.53 refuses the pull, and with merge it keeps all 47.
- Stem 08 says the week is gone "from his main". It is, and it is still in his reflog. Do not change it to "from his laptop". After the rescue, his next pull brings all 47 back; that is in the run and goes in the caption.
- Stem 09: Bao, Jun and Ana pulled at 09:00 in the run. Pip did not.
- Stem 10 is the hash the force push printed in the run, `7e70522`. If the run changes, this line changes.
- Stem 11: "minus your fix" is the rescue dropping Pip's commit from main. Keep those three words.
- Stem 12 is the plain version. The lease compares against your own last fetch, so a background fetch defeats it, and `--force-if-includes` catches that. That goes in the caption.

## Hooks considered

- "Bao, I think I just wiped out a week of everyone's work." The first draft's. A disaster, but nothing pending.
- "Bao, please don't panic, but main just went back in time to last Monday." Curious, but a viewer who does not know what main is gets nothing.
- "Bao, I just deleted a whole week of work for five people, and none of them know yet." Chosen. The number makes it concrete, and "none of them know yet" is a fuse the rest of the reel burns down.
