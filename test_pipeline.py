from rag.pipeline import process_document


def test_process_document(tmp_path):
    # Create a temporary document
    sample = tmp_path / "sample.txt"

    sample.write_text(
        "Ravi AI is a personal AI assistant. " * 20,
        encoding="utf-8"
    )

    # Process the document
    chunks = process_document(sample)

    # Verify results
    assert len(chunks) > 0
    assert all(isinstance(chunk, str) for chunk in chunks)
    assert all(chunk.strip() for chunk in chunks)