from rag.document_manager import add_document
from rag.vector_store import load_vectors


def test_add_document(tmp_path, monkeypatch):
    # Create a temporary sample document
    sample = tmp_path / "sample.txt"
    sample.write_text(
        "Ravi AI is a personal AI assistant. " * 20,
        encoding="utf-8"
    )

    # Use temporary storage instead of the real vector store
    import rag.vector_store as vector_store
    monkeypatch.setattr(
        vector_store,
        "STORE_PATH",
        tmp_path / "vector_store.json"
    )

    # Mock embedding generation to avoid loading the ML model
    monkeypatch.setattr(
        "rag.document_manager.generate_embedding",
        lambda text: [0.1, 0.2, 0.3]
    )

    count = add_document(str(sample))

    records = load_vectors()

    assert count > 0
    assert len(records) == count
    assert records[0]["source"] == str(sample)
    assert records[0]["embedding"] == [0.1, 0.2, 0.3]