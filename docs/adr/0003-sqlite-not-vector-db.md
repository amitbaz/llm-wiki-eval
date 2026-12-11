# SQLite + brute-force search instead of a vector database

Retrieval uses one local SQLite file: FTS5 for BM25 keyword search, plus a table of chunk embeddings keyed by `sha256(chunk text + embedding model + chunker version)`, searched by exact brute-force cosine in numpy. At the target scale (~20k chunks for a few hundred transcripts) exact search measured 6.45 ms per query, so an approximate index buys nothing, while exact search stays deterministic and testable. Raw sources are immutable, so each chunk is embedded once and cached forever; the file is local-only, which keeps private wikis private. Storage sits behind a `VectorStore` interface; move to Chroma/LanceDB/pgvector only past ~1M chunks, multi-user, or hosted deployment.

Claims are embedded into the same table under the same kind of key, so judging an unchanged Claim again embeds nothing.

The BM25 keyword index is the exception to one shared file: it is kept in one SQLite file per Wiki, so a Claim's ranking depends only on that Wiki's Raw Sources and not on whatever other Wikis were indexed before.
