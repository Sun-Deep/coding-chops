# Measurements

From `runs/exfat-01.json`, made by `scripts/measure-one-space.mjs` on an Apple M5 Pro, macOS 26.5.1, bash 3.2, 12 Dec 2026. `exfat-02.json`, and `exfat-03.json` more than an hour later, gave the same counts.

The project is 809 source files from this repository at commit 9671ca7 plus 3 log files, 4.4 MB, copied onto a 64 MB ExFAT disk image. The command ran inside that image only.

| What | Value | Where it shows |
| --- | --- | --- |
| Files before `rm -rf * .log` | 812 | card, line 7, cover |
| Files after | 0 | card |
| What rm receives for `*.log` | `access.log debug.log error.log` | card, line 4 |
| What rm receives for `* .log` | `access.log debug.log docs error.log scripts src .log` | card, lines 4 and 16 |
| Output and exit code | no output, exit 0 | line 6: `-f` says nothing about `.log` not existing |
| Deleted files still on the raw disk, byte for byte | 812 of 812 | card, line 8 |
| Still readable after one 4 MB file is saved | 537, so 275 lost | card, line 12 |
| Which files it landed on, and after how many KB | slots 0 to 274 in disk order | the wall and the card's counter |
| Readable after 11 MB of new files | 0 | not shown |
| `echo rm -rf * .log` | prints the filled-in command, deletes nothing | card, line 16 |
| The same command in a git repository | `.git` survives; `git restore .` brings back 20 of 20 committed files | card, line 18 |

The MB counter on the card runs to the take, not at a measured download speed. The file count beside it is the measured count for that many KB saved.

On an APFS image (`apfs-01.json`) all 812 were also still there after the delete, and 454 after 16 MB of saves. Which files a save lands on depends on the filesystem, so the reel's 275 is for this ExFAT disk and the card says it is a USB drive.
