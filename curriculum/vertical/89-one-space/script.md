# Script

Status: written 12 Dec 2026 for Sunday 13 Dec. Second episode with Moose and Bean. The set is a night storeroom with one wall of 812 pigeonholes, one per deleted file, because the lesson is that `rm` takes the name label off and leaves the box on the shelf.

The shape: the damage is done in frame 0. Moose finds the one character that did it. Bean hopes the files are only hidden, learns they are still on the disk, and has already started a download that is landing on top of them. The count on the wall drops while they argue. It ends on the habit that stops it, then on the question every developer dreads.

Every number is from `runs/exfat-01.json`, and `runs/exfat-02.json` gave the same counts.

## Copy for ElevenLabs

```text
Bean: Moose, I only wanted to delete three log files, and now our whole project is gone!
Moose: You typed a space. Right there, between the star and the dot.
Bean: It's one space!
Moose: A star on its own means everything in this folder. So it deleted everything, and then it went looking for a file called dot log.
Bean: Why didn't it ask me if I was sure?
Moose: Because you typed dash F, and that means don't ask.
Bean: So eight hundred and twelve files are just gone?
Moose: Only their names. Delete takes the label off and calls the space free, but the data stays on the disk until something new lands on it.
Bean: Oh, good. Because I'm downloading a cat video to calm down.
Moose: You're doing what? It's saving that right on top of our files!
Bean: It's only four megabytes!
Moose: That was two hundred and seventy-five files. Stop saving things, and pull the drive out.
Bean: Can we get the rest back?
Moose: From this USB drive, yes, with a recovery tool. But a laptop's SSD can wipe deleted files by itself, so never count on it.
Bean: Then how do I never do this again?
Moose: Put the word echo in front. It shows you exactly what you're about to delete, and deletes nothing.
Bean: That would have been nice to know this morning.
Moose: So when did you last push to git?
Bean: What do you mean by last?
```

## Facts that must stay exact

- `rm -rf *.log` reaches rm as `rm -rf access.log debug.log error.log`. `rm -rf * .log` reaches it as `rm -rf access.log debug.log docs error.log scripts src .log`. The shell fills in the star before rm starts.
- 812 files before, 0 after. All 812 were still on the disk, byte for byte.
- After one 4 MB file was saved to the same disk, 537 could still be read, so 275 were lost.
- `-f` means rm never prompts, and it says nothing about `.log` not existing. The run exits 0 with no output.
- The disk is a 64 MB ExFAT image, a common format for USB drives. On an SSD, TRIM lets the drive erase freed blocks on its own, so recovery can't be relied on.
- `echo rm -rf * .log` prints the command with the star filled in and runs nothing.
