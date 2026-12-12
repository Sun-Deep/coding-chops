# Script

Status: written 11 Dec 2026, the first episode of the cat and dog cast. Moose, the Maine Coon, is the dry skeptic; Bean, the French Bulldog, is the eager one who fails first. The set is their bodega counter at night, because a phone book lives under a shop counter and a cat pushing things off a counter is the joke the lesson rides on.

The shape: Bean opens already reading the book from the first name. Moose opens it in the middle and pushes the half that can't hold the name off the counter, again and again, while Bean panics. The rule comes when Moose lands on the name. Then the catch, sorted data, tied to the database index every developer has waited on. The last beat turns it round: the next customer wants the first name in the book, where reading from the start wins.

Every number spoken or shown is from `runs/search-01.json`. The names are made up: 1,000 surnames and 1,000 first names from the system name list, every pair, sorted.

## Copy for ElevenLabs

```text
Bean: Moose, a customer needs Mary Walter's number, and I already started at the very first name in the book!
Moose: Bean, that phone book has a million names in it.
Bean: Then I'll read faster. Aaron Aaron, Aaron Adam, Aaron Adlai...
Moose: It's in alphabetical order. Watch. The middle says Lin, and Walter comes after Lin, so this whole half is useless.
Bean: You just pushed half the phone book off the counter!
Moose: Half a million names you'll never read. Reiner, after. Starbuck, after. Toft, after.
Bean: Stop throwing the book away, I'm still on the A's!
Moose: Every look throws away half of what's left. A million, then five hundred thousand, then two hundred and fifty thousand.
Moose: Walter, Mary. Twenty looks.
Bean: I would have read nine hundred and eighty-five thousand names before I got there.
Moose: That's binary search. Halve what's left every time, and a million names takes twenty looks.
Bean: So it always wins?
Moose: Only on sorted data. That's all a database index is, a sorted copy, so your query can do this instead of reading every row.
Bean: Next customer wants Aaron Aaron.
Moose: That's the first name in the book.
Bean: One look! Beat that with your nineteen!
```

## Facts that must stay exact

- 1,000,000 names in the book, sorted. The middle name is "Lin, Woody".
- Mary Walter is name 985,568 from the front. Reading from the first name, Bean looks at 985,568 names; spoken as "nine hundred and eighty-five thousand", shown exact.
- Binary search finds her in 20 looks. The first four middles are Lin, Reiner, Starbuck and Toft, and Walter comes after each.
- Each look keeps half: 1,000,000, then 500,000, then 250,000 names left.
- "Aaron, Aaron" is the first name in the book: reading from the front finds it in 1 look, binary search in 19.
