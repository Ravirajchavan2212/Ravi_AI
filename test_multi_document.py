from rag.embedding import generate_embedding
from rag.vector_store import save_vectors, load_vectors


# First document
chunks_1 = [
    "Python is a programming language.",
    "Python supports object-oriented programming."
]

vectors_1 = [
    generate_embedding(chunk) for chunk in chunks_1
]

save_vectors(
    chunks_1,
    vectors_1,
    source="python_notes.txt"
)


# Second document
chunks_2 = [
    "Transistors are semiconductor devices.",
    "CMOS technology is used in VLSI circuits."
]

vectors_2 = [
    generate_embedding(chunk) for chunk in chunks_2
]

save_vectors(
    chunks_2,
    vectors_2,
    source="electronics_notes.txt"
)


# Check stored documents
records = load_vectors()

print("Total stored chunks:", len(records))

for item in records:
    print(
        f"Source: {item['source']} | "
        f"Chunk ID: {item['chunk_id']} | "
        f"Content: {item['chunk']}"
    )