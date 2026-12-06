# Script

Status: written and finalized 5 Dec 2026 without a review round, as the creator asked. A role play of a coding interview with real back and forth: Egg is the interviewer this time, Potato the candidate. Voiced, 2D. The creator allowed it to run longer than a minute so the question can be worked step by step; it is meant to stay under three minutes so one cut works on Facebook, Instagram and YouTube Shorts.

Working title: Build an LRU cache. My first version threw out the wrong key.

## Why this question

"Design an LRU cache" (LeetCode 146) is one of the most asked coding questions at mid and senior level, and it is the one where a candidate can write code that looks right and still fail the interviewer's first test: in JavaScript a Map keeps the order keys went in, and setting a key that is already there does not move it. The follow-ups are the senior part: what you build when the map does not keep order, why the list is doubly linked, and why each node stores its key.

## Shape

Built to be played along with. Three times the interviewer asks something and the video stops for the viewer: the question comes up with two or three answers and a three-second count, then the candidate answers and the right one lights.

- **Cold open.** The failing test, `get(1)` returning -1, and Egg's question about it. Then back to the start.
- **The rules.** Potato asks before he codes whether a get counts as a use. The interviewer's signal needle goes up.
- **The first answer, typed.** A Map, because it keeps insertion order. Each line said as it is typed.
- **Your turn 1.** Capacity two: put 1, put 2, get 1, put 3. Which key is gone?
- **The bug.** Potato says 2, the run says 1 is gone. The shelf shows why: get never moved key 1.
- **The fix, typed.** Delete and set again in get, delete first in put. The run passes.
- **The cost.** Our run: a get on a million keys took 221 ns with the Map and 128,876 ns with an array.
- **Your turn 2.** No ordered map: what do you build?
- **Why doubly linked.** Unlinking needs the node before.
- **Your turn 3.** Evicting the tail: how do you know which key to delete from the map?
- **The verdict.** Through to the next round, and why.

## Copy for ElevenLabs

```text
Egg: Okay, coding round. Build an LRU cache with a fixed capacity, where get and put both run in constant time.
Potato: Before I write anything, can I check one rule? When it's full I throw out the key that was used longest ago, but does reading a key with get count as using it?
Egg: Good question. Yes, a get counts, so the key you just read becomes the newest one.
Potato: Then I'll use a JavaScript Map, because a Map remembers the order its keys went in, so the first key in it is always the oldest.
Potato: The class takes a capacity, keeps it, and starts with an empty Map.
Potato: Get checks whether the key is in the Map. If it isn't, it returns minus one, like the problem asks, and otherwise it returns the value.
Potato: Put sets the value, and if that makes the Map bigger than the capacity, I delete the oldest key. The square brackets take just the first key the Map gives back.
Egg: Let's run it with a capacity of two. Put one, put two, get one, then put three. Which key should be gone?
Potato: Two, because we just read one, so two is the oldest.
Egg: Then why does get one come back as minus one?
Potato: Oh, my get reads the value but never moves the key. Setting a key that's already in a Map keeps its old place, so one still looked like the oldest when three came in.
Potato: So get deletes the key and sets it again, which moves it to the back as the newest.
Potato: And put deletes the key first as well, so updating a key also makes it the newest.
Egg: That passes. Two is gone and one stays. So what does a get cost you now?
Potato: Constant time on average. A Map finds a key by its hash, so even with a million keys a get takes a fraction of a microsecond, but an array would have to search for the key and shift everything after it.
Egg: Now say your language's hash map doesn't keep order. What do you build instead?
Potato: A hash map from each key to a node, and the nodes in a doubly linked list, with the newest at the head and the oldest at the tail.
Egg: Why doubly linked? A single link uses less memory.
Potato: To take a node out of the middle, I have to point the node before it past it. With one link I'd walk the list to find that node, and get wouldn't be constant anymore.
Egg: And when you evict the tail, how do you know which key to delete from the map?
Potato: The node stores its key as well as its value, so the tail tells me which key to remove.
Egg: That's the detail most people miss. You checked the rules before you coded, and when the test failed you found the reason instead of guessing. You're through to the next round.
```

Each line is one stem, `stem-01` to `stem-22`. Stem 10 is also played at the start, as the cold open.

## Typing

Potato types the answer from an empty file at about eight characters a second, and each line starts on the word that names it: the class and constructor on stem 5, `get` on stem 6, `put` on stem 7, the fix in `get` on stem 12 and in `put` on stem 13. Where his words run out before the typing does, the voice waits. The code is `code/lru-first.js`, then `code/lru.js`.

## Facts that must stay exact

- The trace (`runs/lru-01.json`), capacity 2, calls `put(1, 1) put(2, 2) get(1) put(3, 3) get(1) get(2)`:
  - first answer: `put(3, 3)` evicts 1, so the second `get(1)` returns -1 and `get(2)` returns 2;
  - fixed answer: `put(3, 3)` evicts 2, `get(1)` returns 1, `get(2)` returns -1.
- `Map.prototype.set` on a key that is already present changes the value and keeps the key's place in the insertion order (ECMAScript, Map.prototype.set).
- Cost per get on a full cache, median of five rounds, this Mac: the Map answer 56, 52, 64 and 221 ns at 1,000, 10,000, 100,000 and 1,000,000 keys; an array that keeps the order 177, 1,328, 12,989 and 128,876 ns. At a million keys the array is 583 times slower.
- The linked-list follow-up (`code/lru-list.js`) returns the same results as the Map answer on the trace.

The interview and the two speakers are the story. Every number on screen comes from the run.
