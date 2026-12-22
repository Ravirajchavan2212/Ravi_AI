
from rag.document_loader import load_text_file
from rag.chunker import chunk_text


def process_document(file_path):
    # Step 1: Extract text
    text = load_text_file(file_path)

    # Step 2: Divide text into chunks
    chunks = chunk_text(text, chunk_size=200, overlap=40)

    # Step 3: Return the chunks
    return chunks
