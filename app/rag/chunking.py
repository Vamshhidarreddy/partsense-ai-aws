def chunk_text(value: str, size: int=900, overlap: int=120) -> list[str]:
    value=" ".join(value.split())
    if not value: return []
    chunks=[]; start=0
    while start<len(value):
        end=min(start+size,len(value)); chunks.append(value[start:end])
        if end==len(value): break
        start=max(end-overlap,start+1)
    return chunks
