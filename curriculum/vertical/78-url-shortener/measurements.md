# Measurements

From `runs/shortener-01.json`: `scripts/measure-url-shortener.mjs`, 2 Dec 2026, Node 22.14.0, Apple M5 Pro.

| What | Result | On screen |
| --- | --- | --- |
| MD5 of 10,000,000 distinct URLs (`https://shop.example.com/products/<i>?ref=newsletter`), first 7 hex characters | first clash at link 27,331: `/products/14039` and `/products/27330`, both `1d85f72` (full digests `1d85f72a6ddb…` and `1d85f72ee651…`); 184,110 clashes in all | the clash scene |
| 7 base-62 characters from the same hashes | 14 clashes | not on screen |
| 62⁷ | 3,521,614,606,208 | the counter scene |
| at 100,000,000 a month | 2,934 years | the counter scene |
| 100,000,000 in base 62 | `6LAze` | the counter scene, the design |
| blocks of 1,000,000 | 100 counter calls a month against 100,000,000 | the database scene |

The counter's climb between 1 and 100,000,000 is an animation of the same function, not a measurement. The 301/302 lanes show three clicks each; that a 301 is cacheable by default is RFC 9110 section 15.4.2.
