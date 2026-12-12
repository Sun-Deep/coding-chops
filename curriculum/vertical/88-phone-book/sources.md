# Sources

- The names: `/usr/share/dict/propernames`, the system name list on macOS, 1,308 first names. Every name in the book is a pair of entries from it, so no real person's name and number is implied.
- Binary search on a sorted array: Knuth, The Art of Computer Programming, Vol. 3, section 6.2.1. At most floor(log2 n) + 1 comparisons: 20 for 1,000,000.
- A database index as a sorted structure the query can search instead of scanning every row: PostgreSQL documentation, chapter 11, "Indexes" (B-tree indexes keep entries in sorted order). The reel says "a sorted copy" and does not claim an index takes twenty looks; a B-tree narrows by pages, not halves.
