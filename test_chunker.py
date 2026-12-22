from rag.chunker import chunk_text

text = "Python is powerful. RAG helps AI retrieve relevant information. Chunking divides documents into smaller pieces."

chunks = chunk_text(text, chunk_size=50, overlap=10)

for index, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {index}:")
    print(chunk)