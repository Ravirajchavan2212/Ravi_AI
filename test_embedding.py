from rag.embedding import generate_embedding

text = "Python is a programming language."

vector = generate_embedding(text)

print("Embedding dimensions:", len(vector))
print("First 5 values:", vector[:5])