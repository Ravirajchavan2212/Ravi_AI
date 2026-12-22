
import json
from pathlib import Path


STORE_PATH = Path("data/vector_store.json")


def save_vectors(chunks, vectors, source="unknown"):

    if len(chunks) != len(vectors):
        raise ValueError("Chunks and vectors must match.")

    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Load existing records
    existing_records = load_vectors()

    # Remove previous records from the same source
    existing_records = [
        item for item in existing_records
        if item["source"] != source
    ]

    # Add new records
    for index, (chunk, vector) in enumerate(
        zip(chunks, vectors), start=1
    ):
        existing_records.append({
            "chunk_id": index,
            "source": source,
            "chunk": chunk,
            "embedding": vector
        })

    # Save all records
    with STORE_PATH.open("w", encoding="utf-8") as file:
        json.dump(existing_records, file, indent=2)


def load_vectors():

    if not STORE_PATH.exists():
        return []

    with STORE_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)
