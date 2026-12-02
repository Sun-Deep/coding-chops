# Script

Status: written and finalized 2 Dec 2026 without a review round, at the creator's request for a voiced Egg and Potato cut a little over a minute, built in 2D without Blender, with a hook, an engaging conversation and a beginner-friendly explanation. Topic chosen after reviewing the page's past topics and numbers: not SQL (three in a row), DNS never covered, a mistake anyone who has deployed a site has hit.

Working title: I moved our shop to a new server and half our customers can't reach it.

## The mistake

Egg moves the shop to a new server, updates the DNS record to the new address and switches the old server off. The record's TTL is 86,400 seconds. Every internet provider's resolver that looked the shop up in the last day saved the old address and keeps handing it out until its own copy runs out, so those customers are sent to a switched-off server. Lowering the TTL now changes nothing for copies already saved.

## Why this topic

"I changed DNS and it's not working yet" is the most common deploy surprise there is, and most people blame "propagation" without knowing what it is. Nothing propagates: copies expire. It is a decoding key for something the viewer has already waited on.

## Shape

- **0:00.** Half the customers can't reach the shop. Two internet providers on screen: one asked before the move, one after.
- **The cause, checkable.** The provider writes the address down with a timer. Our lab's dig, five seconds apart: TTL 86400, then 86395, then 86390, and our nameserver asked once.
- **Worse.** 86,400 seconds is a day, and the old server is off.
- **The trap.** Lower the TTL to 60 now: our nameserver says 60, the saved copy still says 86,387.
- **The save.** Turn the old server back on and pass everything to the new one.
- **The habit.** TTL 60 a day before; then the old address is gone a minute after the move (our lab: the new address 61 seconds later).

Checked against VR75 and VR76: no SQL, no query run three times, no money total. The danger moves on every line.

## Copy for ElevenLabs

```text
Egg: Potato, I moved our shop to a new server, and half our customers can't reach it!
Potato: Can't reach it? Did you already switch the old server off?
Egg: Yes! I changed our DNS to the new address an hour ago, so the old one isn't needed.
Potato: Customers don't ask our DNS every time. Their internet provider asks once, writes the address down, and keeps it as long as the TTL says.
Egg: Our TTL is eighty six thousand four hundred seconds. That's a whole day!
Potato: So anyone whose provider asked yesterday keeps the old address until tomorrow.
Egg: Then I'll change the TTL to sixty seconds right now!
Potato: Too late. The TTL is written on the copy they already saved, and that copy still says a day.
Egg: So we just lose a whole day of customers?
Potato: No. Turn the old server back on, and pass everything it gets to the new one until the last copy runs out.
Egg: It's back, and orders are coming in again. So how do I move next time?
Potato: Set the TTL to sixty seconds a day before. Then the old address is forgotten one minute after you move.
```

Each line is one stem, `stem-01` to `stem-12`.

## Facts that must stay exact

- A recursive resolver caches an answer for the TTL the authoritative server gave with it, counting it down, and answers from that copy without asking again until it expires. Measured with unbound 1.23.1 in our lab.
- Changing the record or its TTL at the authoritative server does not change copies already cached; the resolver's owner can flush its cache, the domain owner cannot.
- 86,400 seconds is 24 hours.
- The lab: first lookup asks our nameserver; 5 and 10 seconds later the resolver answers from memory with TTL 86395 and 86390; after the move our nameserver says 203.0.113.20 while the resolver says 203.0.113.10 with TTL 86390; after lowering the TTL to 60 the resolver still says 203.0.113.10 with 86387; with TTL 60 set before the move, the resolver gives the new address 61 seconds after it.

The shop, Egg, Potato, the hour and the two providers are the story. Addresses are from the documentation range. Every number on screen comes from `runs/lab-01.json`.
