# Sources

- The star is filled in by the shell, and a leading dot has to be matched explicitly unless `dotglob` is set: [Bash manual, 3.5.8 Filename Expansion](https://www.gnu.org/s/bash/manual/html_node/Filename-Expansion.html). Both are also in the run.
- `rm -f` removes files without prompting for confirmation and prints nothing for a file that doesn't exist: `man rm`, macOS 26.5.
- ExFAT keeps an allocation bitmap where a set bit means the cluster is in use and not free for new files, and an in-use flag on each directory entry: [Microsoft, exFAT file system specification](https://learn.microsoft.com/windows/win32/fileio/exfat-specification). That the bytes stay after a delete is measured here, not taken from the specification.
- On an SSD the operating system can tell the drive which blocks are free (TRIM), and the drive erases them in its own time, after which recovery can be difficult or impossible: [Trim (computing)](https://en.wikipedia.org/wiki/Trim_(computing)). The reel says an SSD "can" wipe them, not that it always has.
