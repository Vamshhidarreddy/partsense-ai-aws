from pathlib import Path
from app.rag.ingest import ingest_file
if __name__=="__main__":
    total=0
    for p in Path("data/sample_manuals").glob("*"):
        if p.suffix.lower() in {".md",".txt",".pdf"}:
            n=ingest_file(str(p)); print(p.name,n); total+=n
    print("New chunks:",total)
