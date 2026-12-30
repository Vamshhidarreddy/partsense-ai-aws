from sqlalchemy import text

from app.db import engine
from app.config import settings
from app.providers.embeddings import embed_texts


def retrieve(question: str) -> list[dict]:
    # Generate the question embedding
    vector = embed_texts([question])[0]
    vector_text = "[" + ",".join(map(str, vector)) + "]"

    # Materialize candidate rows before similarity ranking.
    # This avoids the problematic query-planner execution path.
    query = text("""
        WITH candidates AS MATERIALIZED (
            SELECT
                dc.chunk_id,
                dc.document_id,
                dc.page_number,
                dc.content,
                dc.embedding
            FROM document_chunks dc
        )
        SELECT
            c.chunk_id,
            d.filename,
            c.page_number,
            c.content,
            c.embedding <=> CAST(:v AS vector) AS distance
        FROM candidates c
        JOIN documents d
            ON d.document_id = c.document_id
        ORDER BY distance
        LIMIT :k
    """)

    with engine.connect() as conn:
        rows = conn.execute(
            query,
            {
                "v": vector_text,
                "k": settings.retrieval_top_k
            }
        ).mappings().all()

    return [dict(row) for row in rows]