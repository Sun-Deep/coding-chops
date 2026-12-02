# Measurements

Every number on screen is from `runs/lab-01.json`: `scripts/measure-dns-ttl.mjs`, 2 Dec 2026, Apple M5 Pro. Our nameserver answers `shop.test` on 127.0.0.1:5302 (written for the lab, real DNS packets); unbound 1.23.1 on 127.0.0.1:5354 is the providers' resolver, with a stub zone pointing at our nameserver; dig is the customer.

| Step | Result | On screen |
| --- | --- | --- |
| First lookup | resolver says 203.0.113.10, TTL 86400; nameserver asked 1 time | provider A's note, "asked our DNS: 1 time" |
| 5 s and 10 s later | TTL 86395 and 86390, nameserver still asked 1 time | the note's timer stepping down |
| After the move | nameserver 203.0.113.20; resolver still 203.0.113.10, TTL 86390 | our DNS against provider A's note |
| TTL lowered to 60 after the move | nameserver TTL 60; resolver still 203.0.113.10, TTL 86387 | "TTL 60, now?" |
| Flush (resolver's owner only) | resolver gives 203.0.113.20 | not on screen; in sources |
| TTL 60 first, then move | resolver old address just after the move, new address 61 s later | the replay, "61 s after the move" |

86,400 seconds as 24 hours is arithmetic. The two providers, the hour, the customers and the orders are the story; 203.0.113.0/24 is the documentation range.
