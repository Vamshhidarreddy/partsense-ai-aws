# Interview walkthrough
PartSense AI is an automotive technical-document assistant. It ingests reference documents, chunks them, creates embeddings, stores vectors in PostgreSQL/pgvector, retrieves evidence for a question and uses Amazon Bedrock to generate a grounded answer. FastAPI exposes the workflow and LangGraph coordinates retrieval and generation.

Explain: ingestion -> chunking -> embedding -> vector storage -> query embedding -> retrieval -> prompt grounding -> response with source references. Citation ID checks do not prove semantic entailment. Explain only the components you actually implemented, tested or deployed; do not claim employer or production deployment without evidence.
