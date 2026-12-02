# Vertical 77: I moved our shop and half our customers can't reach it

Status: rendered and checked on 2 Dec 2026; waiting on the creator's watch and understanding check. Nothing is committed.

Egg and Potato, voiced, 2D in Remotion. Egg moves the shop to a new server, updates DNS and switches the old server off. Internet providers that looked the shop up in the last day keep the old address for the record's TTL, 86,400 seconds, so their customers are sent to a switched-off server. Lowering the TTL now does not reach copies already saved. Potato turns the old server back on and passes its requests to the new one; next time, TTL 60 a day before the move.

Measured in a DNS lab on this Mac (`scripts/measure-dns-ttl.mjs`): a small authoritative nameserver written for it and unbound 1.23.1 as the providers' caching resolver, dig as the customer. `runs/lab-01.json`. The reel is `src/vertical/77-dns-ttl/`.
