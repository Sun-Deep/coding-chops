# Vertical 81: Fix our search, an AI interview question

Status: rendered and checked on 6 Dec 2026; waiting on the creator's watch and understanding check. Nothing is committed.

The creator asked for a basic AI interview question that a senior software engineer is expected to answer. Egg interviews, Potato answers. The help center's keyword search gets zero results for "you took my money twice" although there is an article on duplicate payments. Potato fixes it with embeddings and cosine similarity, says a brute-force scan of a million vectors is too slow per search and reaches for an approximate index, then catches the senior trap: embeddings rank the wrong error code first for "E1042", so he runs keyword and vector search together. Three "your turn" stops, with the search box and its results visible above them.

Voiced, 2D in Remotion, 1:43.4.

## Files

`script.md` holds the lines and the facts. `data/articles.json` is the 24 help articles searched. `runs/search-01.json` is from `scripts/measure-semantic-search.mjs`, which runs the all-MiniLM-L6-v2 model already cached on this Mac through onnxruntime-node, with BERT's WordPiece tokenizer written out in the script; nothing was downloaded. `measurements.md` traces every score and time on screen to it. `recording.md` says how the voice was made and laid out by `scripts/vr81-pace.mjs`. The reel is `src/vertical/81-semantic-search/`.
