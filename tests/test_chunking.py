from app.rag.chunking import chunk_text
def test_empty(): assert chunk_text("")==[]
def test_short(): assert chunk_text("hello")==["hello"]
def test_overlap():
    c=chunk_text("a"*2200,900,100)
    assert len(c)==3 and c[0][-100:]==c[1][:100]
