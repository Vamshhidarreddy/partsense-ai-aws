# Architecture
FastAPI validates requests. LangGraph coordinates retrieval and answer generation. The retriever embeds the query and runs cosine-distance search in pgvector. Retrieved evidence is passed to Amazon Bedrock Converse with grounding instructions. The API returns the answer, source references and human-review status.

Local BGE embeddings retain a 384-dimensional index for low-cost development. Bedrock Titan embeddings are optional; changing embedding models requires re-embedding every chunk consistently. Never mix vectors from different models in one index.
