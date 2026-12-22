from rag.similarity import cosine_similarity

A = [1, 2]
B = [2, 1]

result = cosine_similarity(A, B)

print("Cosine similarity:", result)