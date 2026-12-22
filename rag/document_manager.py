
from rag.document_loader import load_text_file
from rag.chunker import chunk_text
from rag.embedding import generate_embedding
from rag.vector_store import save_vectors, load_vectors


def add_document(file_path):

    # Step 1: Read the document
    text = load_text_file(file_path)

    # Step 2: Divide it into chunks
    chunks = chunk_text(text, chunk_size=200, overlap=40)

    # Step 3: Generate embeddings
    vectors = [
        generate_embedding(chunk) for chunk in chunks
    ]

    # Step 4: Save chunks and embeddings
    save_vectors(
        chunks,
        vectors,
        source=str(file_path)
    )

    return len(chunks)
def delete_document(source):

    records = load_vectors()

    updated_records = [
        item for item in records
        if item["source"] != source
    ]

    if len(updated_records) == len(records):
        return False

    from rag.vector_store import STORE_PATH
    import json

    with STORE_PATH.open("w", encoding="utf-8") as file:
        json.dump(updated_records, file, indent=2)

    return True