# Vertical 90: 10 ports every developer should know

Status: posted Monday 14 Dec 2026, Facebook 8:01 AM and Instagram 8:46 PM Kathmandu time, the first day of the daily plan in `docs/research/2026-12-13-growth-strategy.md`.

A silent cheat sheet in the format of the page's biggest reel, 10 Git Commands (2.48M views, 15,124 follows): ten facts, 13 seconds, one frame worth saving. It is built in Blender rather than on a flat card.

Set: a cutaway building at night, the front wall off. The building is one server with one IP address (203.0.113.10, a documentation address, lettered on the parapet). Its ten rooms are the ports, all on screen for the whole cut: 22, 25, 53, 80 and 443 on the left, 3000, 3306, 5432, 6379 and 27017 on the right. Each room's sign shows the number, what it's for and the protocol or kind. Orange packets come in on the street cable, rise up the glass shaft and slide into the room whose port they carry. The room lights, its object reacts (the key turns, the letter drops, the directory opens, the screen comes on, a drawer slides out, a note appears) and its sign rim and number turn orange while it lands.

Two earlier versions were dropped on 13 Dec: a walk down a hotel corridor showed one port at a time and was hard to follow, and a flat wall of post office boxes was called flat and boring.

Ports: 22 SSH, 25 SMTP, 53 DNS, 80 HTTP, 443 HTTPS, 3000 dev server, 3306 MySQL, 5432 PostgreSQL, 6379 Redis, 27017 MongoDB. None of these topics has been posted before (checked against every `curriculum/vertical/*/README.md` and the covered list in memory).

## Exceptions, recorded

- Cheat sheets carry no voice, as an exception to the voice-over default. That is the format that did 2.48M.
- 3000 is not an IANA assignment (IANA lists it as hbci). It is shown as "dev server" because Next.js defaults to it (read from its CLI in `runs/ports.json`) and many other dev servers do the same.

## Files

- `runs/ports.json`: where each number was read on this machine: `/etc/services`, `postgres -C port` on a fresh cluster, and the defaults in installed Next.js, ioredis and TypeORM.
- `scripts/blender/ten-ports/film.py` and `render.sh`: the film, 391 frames. With `EXPORT=1` it writes `src/vertical/90-ten-ports/signs.json` (each sign's corners in frame pixels, per frame) and `timing.json` (packet arrival times).
- `src/vertical/90-ten-ports/`: the reel and the cover.
