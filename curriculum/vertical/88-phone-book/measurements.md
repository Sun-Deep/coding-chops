# Measurements

From `runs/search-01.json`, made by `scripts/measure-phone-book.mjs` on an Apple M5 Pro, Node 22.14.0, 11 Dec 2026.

The book is 1,000,000 made-up names: 1,000 surnames and 1,000 first names taken at even steps from `/usr/share/dict/propernames`, every "Surname, First" pair, sorted. No real people.

| What | Value | Where it shows |
| --- | --- | --- |
| Names in the book | 1,000,000 | headline, card, cover |
| "Walter, Mary" from the front | name 985,568 | card; spoken as "nine hundred and eighty-five thousand" |
| Reading every name until "Walter, Mary" | 985,568 looks | card |
| Binary search for "Walter, Mary" | 20 looks | card, line 9, cover |
| First four middles | Lin, Reiner, Starbuck, Toft; Walter comes after each | lines 4 and 6, card |
| Names left after each look | 1,000,000, 500,000, 250,000, 125,000 ... | line 8, card pill |
| "Aaron, Aaron", the first name: reading | 1 look | line 16, card |
| "Aaron, Aaron": binary search | 19 looks | line 16, card |
| Time, reading to "Walter, Mary" | 1.08 ms, median of 25 | card |
| Time, binary search to "Walter, Mary" | 0.67 µs, median of 25 | card |

The film's halves are exactly half the paper left each time, so the stack's thickness is the count of names left. After the fourth half the slices are thinner than a page can be drawn and are shown at a page's thickness.
