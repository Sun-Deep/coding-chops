# Script

Status: written and finalized 6 Dec 2026 without a review round, as the creator asked. The creator asked for a basic AI interview question that a senior software engineer is expected to answer. A mock interview: Egg interviews, Potato answers. Voiced, 2D, under 2:30.

Working title: Our search can't find "you took my money twice". Fix it.

## Why this question

Almost every team adding AI to a product starts with search over its own documents, and the interview version is: keyword search misses an obvious match, how do you fix it? The basic answer is embeddings and cosine similarity. The senior answers are the follow-ups: comparing against every vector doesn't scale, so you use an approximate index, and embeddings are bad at exact strings like error codes, so you run keyword and vector search together. Every step has a result from a real model on this Mac.

## Shape

Three stops, each after one of Egg's questions, with the problem on screen while the viewer answers.

- **The problem.** "you took my money twice" gets zero keyword results; the duplicate payments article shares none of its words.
- **Stop 1: how would you find it?** Embeddings. The duplicate payments article scores 0.351, first of 24.
- **Stop 2: a million chunks, compare against every one?** One query against a million vectors took 244 ms; an approximate index (HNSW).
- **Stop 3: search for E1042.** The model splits it into e, 10, 42; E1024 comes first and the right article third. Keyword search finds it exactly.
- **The fix.** Run both and merge the rankings: hybrid search gets both queries right.

Compared with VR80: Egg interviews and Potato answers, no snippets, and the stops ask how to fix it rather than what it prints.

## Copy for ElevenLabs

```text
Egg: AI round. Our help center search is keyword based. A customer types, you took my money twice, and gets zero results, even though we have an article about duplicate payments. How would you fix it?
Potato: Keyword search only matches words, and that article never says took, money or twice. So I'd turn every article and every query into an embedding, a list of numbers where similar meanings land close together, and return the closest ones.
Egg: Close how? How do you actually compare two of them?
Potato: Cosine similarity, which is the angle between them. With a small open model, the duplicate payments article scored point three five, the highest of all twenty four.
Egg: Fine for twenty four articles. We have a million chunks. Do you compare every search against all of them?
Potato: Not on every search. One query against a million vectors took a quarter of a second on one core in our test, so I'd use an approximate index like HNSW, which only checks a small part of the data and gives up a little accuracy.
Egg: Last one. A customer searches for the error code E ten forty-two. What does your search return?
Potato: Probably the wrong article. The model splits the code into pieces like E, ten and forty-two, so E ten twenty-four looked closer, and the right one came third.
Potato: So I'd run keyword search and vector search together and merge the two rankings. Exact codes win on keywords, and meaning wins on vectors.
Egg: Good. Most candidates stop at embeddings, and you found exactly where they break.
```

Each line is one stem, `stem-01` to `stem-10`.

## Facts that must stay exact

- 24 help articles (`data/articles.json`). Keyword search is BM25 over title and body with common words dropped; the semantic search is all-MiniLM-L6-v2 (384 numbers, the ONNX export cached on this Mac), mean pooled and normalised, compared by cosine similarity (`runs/search-01.json`).
- "you took my money twice": BM25 matches 0 articles. The embedding ranks "Duplicate payment refunds" first at 0.351; next is "How to use a coupon" at 0.259.
- "E1042": the tokenizer splits it into `e`, `##10`, `##42`. The embedding ranks Error E1024 first (0.492), E4012 second (0.433) and E1042 third (0.404). BM25 finds E1042 alone.
- Reciprocal rank fusion of the two rankings (k = 60) puts the right article first for both queries.
- One query against 1,000,000 random 384-number vectors, a dot product each, in Node on one core: 244 ms (median of five).
- Other phrasings of the same complaint were tried and are kept in the run. The small model does not always win: "I was charged twice for one order" puts the delivery fee article first, because its title also says "charged".

The interview and the two speakers are the story. Every number on screen comes from the run.
