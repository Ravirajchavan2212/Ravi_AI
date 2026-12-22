from rag.embedding import generate_embedding
from rag.ranker import rank_chunks
from rag.vector_store import load_vectors


def retrieve_relevant_chunks(query, top_k=3):

    # Step 1: Load stored documents and embeddings
    stored_data = load_vectors()

    if not stored_data:
        raise ValueError("No stored document embeddings found.")

    # Step 2: Generate embedding for the user's query
    query_vector = generate_embedding(query)

    # Step 3: Rank complete document records
    results = rank_chunks(
        query_vector,
        stored_data,
        top_k
    )

    return results