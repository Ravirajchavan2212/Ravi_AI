from rag.similarity import cosine_similarity


def rank_chunks(query_vector, stored_data, top_k=3):

    results = []

    for item in stored_data:

        score = cosine_similarity(
            query_vector,
            item["embedding"]
        )

        results.append({
            "chunk": item["chunk"],
            "score": score,
            "source": item["source"],
            "chunk_id": item["chunk_id"]
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]