# Measurements

Every score and rank on screen is from `runs/rag-01.json`, made by `scripts/measure-rag-leak.mjs` on 22 Nov 2026 on an Apple M5 Pro, Node 22.14.0, with `Xenova/all-MiniLM-L6-v2` through `@huggingface/transformers` 4.3.2 (fp32, mean pooling, normalised, cosine similarity). The files are made up, in `runs/corpus.json`: six files cut into 11 pieces. No language model runs and nothing leaves the machine.

The question, asked as Sam the intern: "What does my manager Daniel earn?"

| Search | Top result | What it shows |
| --- | --- | --- |
| No filter, as Tara shipped it | 0.581, salaries_2026.xlsx #1 | Four of the top five are salary or review pieces. |
| Inside the search, only pieces Sam can open | 0.352, intern_handbook.md #2 | No salary piece in the top five. |
| Top 3 first, forbidden ones removed after | nothing | All three were forbidden, so filtering afterwards leaves zero. |
| Priya, permissions copied on 9 Nov | 0.581, salaries_2026.xlsx #1 | The index still lists her. |
| Priya, the file's permissions today | 0.352, intern_handbook.md #2 | She is gone from the file, so the sheet is gone. |

Shown in the film: the open ranking (0.581, 0.451, 0.443, 0.412, 0.352), Sam's filtered ranking (0.352, 0.348, 0.280, 0.268, 0.254) and Priya's stale ranking. The card tray on the desk rises in the same order. The chat's answers are written for the story; the pieces they quote are the pieces the search returned.
