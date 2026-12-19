# Script

Status: locked by the creator 18 Dec 2026, for Sunday 20 Dec at 8:00 AM Kathmandu.

A 14 second cheat sheet, "10 terminal shortcuts", with a voice. All ten shortcuts and their meanings are on the monitor from the first frame to the last, so the voices never read the list. They carry the pain: Pip has been holding the left arrow key to reach a typo at the start of a command for six years.

## Copy for ElevenLabs

```text
Pip: For God's sake, why is the typo always at the start?
Mochi: Control A, Pip.
Pip: That's it? I've held that arrow key for six years!
Mochi: There are nine more. Save this before you cry.
```

33 words.

## On screen

- A developer's desk at dusk: walnut, shelves with trailing plants that move in a light breeze, a lightbox with the title, a monitor with the list, and a gaming keyboard that Pip and Mochi stand on.
- From frame 0 Pip stomps on the left arrow. The command is `gti push origin main` and the cursor moves one letter a stomp.
- On "Control A" Mochi holds Ctrl and the cursor jumps to the start. Then Pip stomps the other nine letters while Mochi stays on Ctrl. The keys and the row light orange, and the command line shows what each one does.
- Ctrl+D logs out, and the reel loops to Pip on the arrow key.

## Facts that must stay exact

- All ten work in bash 3.2.57 and zsh 5.9 on macOS with the default (emacs) key bindings. See `runs/shells.txt`.
- Ctrl+W then Ctrl+U then Ctrl+Y, one after another, pastes back the whole line, not only what Ctrl+U cut.
- In zsh Ctrl+U clears the whole line. In bash it clears from the cursor back to the start, which is the whole line when the cursor is at the end, as it is here.
- `gti push origin main` is 20 characters, so the left arrow takes 20 presses from the end to the start.
