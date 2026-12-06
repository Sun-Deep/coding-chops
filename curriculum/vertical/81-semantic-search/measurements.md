# Measurements

From `runs/search-01.json`: `scripts/measure-semantic-search.mjs`, 6 Dec 2026, Node 22.14.0, Apple M5 Pro. Model: sentence-transformers/all-MiniLM-L6-v2, the ONNX export cached from Qdrant, 384 numbers, mean pooled and normalised. Keyword search: BM25 (k1 1.2, b 0.75) over title and body, common words dropped. 24 articles in `data/articles.json`.

| What | Result | On screen |
| --- | --- | --- |
| "you took my money twice", BM25 | 0 articles match | "0 results" |
| the same, embeddings | Duplicate payment refunds 0.351, How to use a coupon 0.259, Error E1402 0.249 | the results list; "cosine 0.351, best of 24"; the angle drawn at arccos 0.351 |
| the query's and the article's vectors | 384 numbers each | the two strips, drawn from the values |
| "E1042" tokens | `e`, `##10`, `##42`; "E1024" is `e`, `##10`, `##24` | the token chips |
| "E1042", embeddings | Error E1024 0.492, Error E4012 0.433, Error E1042 0.404 | the results list, E1024 in orange |
| "E1042", BM25 | Error E1042, the only match | the table, keyword column |
| reciprocal rank fusion (k 60) | the right article first for both queries | the hybrid results and column |
| one query against 1,000,000 random 384-number vectors, one core | 244 ms, median of five (239 to 269 ms) | "every vector: 244 ms" |

Every phrasing tried for the first query is in the run. The model is not always right: "I was charged twice for one order" puts the delivery fee article first, since its title also says "charged". The field of dots is a picture of a million vectors, not a million dots; the index's path through it is a drawing of how an approximate index looks at a few, with no number on it.
