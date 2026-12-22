from rag.embedding import generate_embedding
from rag.vector_store import save_vectors, load_vectors

chunks = [
    "Python is a programming language.",
    "RAG retrieves relevant information from documents.",
    "Transistors are semiconductor devices."
]

# Generate embeddings once
vectors = [generate_embedding(chunk) for chunk in chunks]

# Save chunks and embeddings
save_vectors(chunks, vectors, source="electronics_notes.txt")

print("Vectors saved successfully!")

# Load saved data
stored_data = load_vectors()

print("Number of stored chunks:", len(stored_data))
print("First chunk:", stored_data[0]["chunk"])
print("Embedding dimensions:", len(stored_data[0]["embedding"]))