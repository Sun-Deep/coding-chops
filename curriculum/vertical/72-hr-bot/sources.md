# Sources

No incident is claimed. The story, the company, the people and the figures are made up. What has to be true is the mechanism, and it is the standard one:

- A RAG chatbot embeds pieces (chunks) of documents, finds the pieces closest to the question by vector similarity, and puts them into the model's input. Similarity search ranks by closeness to the question alone unless the query filters on something else. Rebuilt and measured in `runs/rag-01.json`.
- An instruction in a system prompt is not access control. A model can be talked out of it, and anything else that shows retrieved pieces, such as a sources panel, shows them whatever the model says.
- Document-level permissions are enforced by storing each source document's allowed users and groups on its chunks and filtering the vector search by the asker's identity, taken from their authenticated session. Search products describe this as security trimming or permission-aware retrieval.
- Permissions copied into an index are only as current as the last sync. Either propagate permission changes to the index, or check the source system's permissions at query time, which costs a lookup per question.
