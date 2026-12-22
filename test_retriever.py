from rag.retriever import retrieve_relevant_chunks

query = "Explain CMOS technology in VLSI."

results = retrieve_relevant_chunks(query, top_k=3)

for item in results:
    print("\nSimilarity:", round(item["score"], 4))
    print("Source:", item["source"])
    print("Chunk ID:", item["chunk_id"])
    print("Content:", item["chunk"])