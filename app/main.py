from pathlib import Path
import tempfile
from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db import get_db,ping_db
from app.agent.graph import agent
from app.rag.ingest import ingest_file
from app.config import settings
app=FastAPI(title="PartSense AI",version="1.0.0")
@app.get("/health")
def health():
    try:
        ping_db()
        return {"status":"ok","llm_provider":settings.llm_provider,"embedding_provider":settings.embedding_provider}
    except Exception as e: raise HTTPException(503,detail=f"Database unavailable: {type(e).__name__}")
@app.post("/chat")
def chat(payload: dict):
    question=payload.get("question","")
    if not isinstance(question,str) or len(question)<3: raise HTTPException(422,"question must contain at least 3 characters")
    result=agent.invoke({"question":question})
    sources=[{"id":f"S{i}","filename":x["filename"],"page":x.get("page_number"),"chunk_id":x["chunk_id"]}
             for i,x in enumerate(result.get("evidence",[]),1)]
    return {
        "answer": result["answer"],
        "sources": sources,
        "needs_human_review": result.get("needs_human_review", False),
        "review_reason": result.get("review_reason"),
        "escalation_id": result.get("escalation_id")
    }
@app.post("/documents/ingest")
def ingest(file: UploadFile=File(...)):
    suffix=Path(file.filename or "upload.txt").suffix.lower()
    if suffix not in {".txt",".md",".pdf"}: raise HTTPException(400,"Only PDF, TXT and Markdown supported")
    data=file.file.read(15*1024*1024+1)
    if len(data)>15*1024*1024: raise HTTPException(413,"File too large")
    with tempfile.NamedTemporaryFile(suffix=suffix,delete=False) as tmp:
        tmp.write(data); path=tmp.name
    try: return {"filename":file.filename,"chunks_added":ingest_file(path, original_filename=Path(file.filename or 'upload.txt').name)}
    finally: Path(path).unlink(missing_ok=True)
@app.get("/parts")
def parts(db:Session=Depends(get_db)):
    return [dict(x) for x in db.execute(text("SELECT * FROM parts ORDER BY part_id")).mappings()]
@app.get("/vehicles")
def vehicles(db:Session=Depends(get_db)):
    return [dict(x) for x in db.execute(text("SELECT * FROM vehicles ORDER BY vehicle_id")).mappings()]

@app.get("/escalations")
def list_escalations(
    status: str = "open",
    db: Session = Depends(get_db)
):
    if status not in {"open", "resolved"}:
        raise HTTPException(
            status_code=400,
            detail="Status must be open or resolved"
        )

    query = text("""
        SELECT event_id, question, reason, status, created_at
        FROM escalation_events
        WHERE status = :status
        ORDER BY created_at DESC
    """)

    records = db.execute(
        query,
        {"status": status}
    ).mappings().all()

    return [dict(record) for record in records]


@app.patch("/escalations/{event_id}")
def resolve_escalation(
    event_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE escalation_events
        SET status = 'resolved'
        WHERE event_id = :event_id
        AND status = 'open'
        RETURNING event_id, question, reason, status, created_at
    """)

    record = db.execute(
        query,
        {"event_id": event_id}
    ).mappings().first()

    if record is None:
        db.rollback()
        raise HTTPException(
            status_code=404,
            detail="Open escalation not found"
        )

    db.commit()

    return dict(record)
