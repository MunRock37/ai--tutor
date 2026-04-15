def test_retriever_defined():
    from rag.retriever import retrieve
    assert callable(retrieve)

def test_ingest_has_main():
    from rag.ingest import main
    assert callable(main)
