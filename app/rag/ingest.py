import hashlib
from pathlib import Path
from sqlalchemy import text
from app.db import engine
from app.providers.embeddings import embed_texts
from app.rag.chunking import chunk_text
def ingest_file(path: str, original_filename: str | None = None) -> int:
    p=Path(path); raw=p.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    if p.suffix.lower()==".pdf":
        from pypdf import PdfReader
        pages=[(i+1,x.extract_text() or "") for i,x in enumerate(PdfReader(str(p)).pages)]
    else: pages=[(None,raw.decode("utf-8",errors="ignore"))]
    pieces=[(page,c) for page,value in pages for c in chunk_text(value)]
    if not pieces: return 0
    vectors=embed_texts([c for _,c in pieces])
    with engine.begin() as conn:
        old=conn.execute(text("SELECT document_id FROM documents WHERE sha256=:h"),{"h":digest}).scalar()
        if old: return 0
        did=conn.execute(text("INSERT INTO documents(filename,sha256,authority,revision) VALUES(:f,:h,'demo_reference','sample') RETURNING document_id"),
                         {"f":Path(original_filename).name if original_filename else p.name,"h":digest}).scalar_one()
        for i,((page,content),vec) in enumerate(zip(pieces,vectors)):
            conn.execute(text("""INSERT INTO document_chunks(document_id,chunk_index,content,page_number,embedding,embedding_model)
            VALUES(:d,:i,:c,:p,CAST(:v AS vector),:m)"""),
            {"d":did,"i":i,"c":content,"p":page,"v":"["+','.join(map(str,vec))+"]","m":settings_model()})
    return len(pieces)
def settings_model():
    from app.config import settings
    return settings.local_embedding_model if settings.embedding_provider=="local" else settings.bedrock_embedding_model_id
