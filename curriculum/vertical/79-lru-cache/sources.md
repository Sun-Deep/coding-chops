# Sources

- LeetCode 146, "LRU Cache": the problem, the stub and the convention that a missing key returns -1, with get and put in O(1) average time.
- ECMAScript, Map objects: iteration follows insertion order, and `Map.prototype.set` on a key that is already present replaces the value in place, so the key keeps its position. That is the bug in the first answer and why the fix deletes before it sets.
- The hash map plus doubly linked list design, with a node that stores its key so eviction can delete it from the map, is the standard answer in interview guides for this question; the numbers here are our own.
