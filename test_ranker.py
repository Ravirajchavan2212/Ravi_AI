from rag.ranker import rank_chunks


def test_rank_chunks():
    query_vector = [1, 2]

    stored_data = [
        {
            "chunk": "Python is a programming language",
            "embedding": [1, 1],
            "source": "python.txt",
            "chunk_id": 1
        },
        {
            "chunk": "RAG helps AI retrieve information",
            "embedding": [1, 2],
            "source": "rag.txt",
            "chunk_id": 1
        },
        {
            "chunk": "Electronics uses transistors",
            "embedding": [2, 1],
            "source": "electronics.txt",
            "chunk_id": 1
        }
    ]

    results = rank_chunks(
        query_vector,
        stored_data,
        top_k=2
    )

    assert len(results) == 2
    assert results[0]["chunk"] == "RAG helps AI retrieve information"
    assert results[0]["score"] > results[1]["score"]