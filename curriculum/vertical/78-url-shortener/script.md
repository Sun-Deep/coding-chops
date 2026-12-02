# Script

Status: written and finalized 2 Dec 2026 without a review round. The creator asked for a role play of a system design interview: an interviewer asking, a candidate answering, back and forth like a real interview. Potato is the interviewer, Egg the candidate. Voiced, 2D, about a minute. The series is mid and senior interview prep.

Working title: Design a URL shortener. My first answer collided at link 27,331.

## Why this question

"Design a URL shortener" is the most asked system design question there is, and every candidate's first answer is the same: hash the URL and keep a few characters. The interviewer's follow-ups are what separate levels: collisions, the size of the code space, the single counter, and the redirect code. Each one has a number the viewer can check.

## Shape

- **0:00.** The question, and Egg's confident first answer.
- **Trap 1, checkable.** Two links, same seven characters: our run found the first clash at link 27,331 (two product URLs, both `1d85f72`), and 184,110 clashes in ten million.
- **Fix 1.** A counter in base 62. 62⁷ is 3,521,614,606,208 codes: 2,934 years at 100 million a month.
- **Trap 2.** One database hands out every number.
- **Fix 2.** Blocks of a million: 100 calls a month, not 100,000,000.
- **Trap 3.** 301 or 302. A 301 is cached by the browser, so later clicks never reach us to be counted.
- **The verdict.** Every choice came with a reason.

## Copy for ElevenLabs

```text
Potato: Design a URL shortener, like bitly, for a hundred million new links a month. Go.
Egg: Easy. I hash the long URL with MD5 and keep the first seven characters as the short code.
Potato: Two different links, same seven characters. Then what?
Egg: That's so unlikely it'll basically never happen.
Potato: We hashed ten million links. The first clash came at link twenty seven thousand, and a hundred and eighty four thousand clashed in total.
Egg: Okay, no hashing then. A counter gives every new link the next number, written in base sixty two.
Potato: How long until the codes need an eighth character?
Egg: Sixty two to the seventh is three and a half trillion. At a hundred million a month, that's about three thousand years.
Potato: Your counter lives on one database, and every new link asks it. It goes down.
Egg: Then each server grabs a block of a million numbers, so it asks a hundred times a month, not a hundred million.
Potato: Last one. Do you redirect with a 301 or a 302?
Egg: A 302. A 301 gets cached by the browser, and then we never see the clicks we're supposed to count.
Potato: That's the answer I wanted. Every choice came with a reason.
```

Each line is one stem, `stem-01` to `stem-13`.

## Facts that must stay exact

- Our run (`runs/shortener-01.json`): MD5 of 10,000,000 distinct URLs, first 7 hex characters: first clash at link 27,331 (`/products/14039` and `/products/27330` both `1d85f72`), 184,110 clashes in all. 7 base-62 characters from the same hashes: 14 clashes.
- 62⁷ = 3,521,614,606,208. At 100,000,000 a month that is 2,934 years. 100,000,000 in base 62 is `6LAze`.
- A block of 1,000,000 numbers per request: 100 counter requests a month at 100,000,000 links.
- A 301 is cacheable by default (RFC 9110, section 15.4.2), so a browser may go straight to the long URL next time; a 302 is not cached unless told to be.

The interview, the scale and the two speakers are the story. Every number on screen comes from the run or the arithmetic above.
