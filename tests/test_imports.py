def test_core_imports():
    from app.rag.chunking import chunk_text
    from app.providers.llm import generate
    assert chunk_text("abc")==["abc"]
