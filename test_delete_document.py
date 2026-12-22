from rag.document_manager import delete_document
from rag.vector_store import load_vectors

source = "sample.txt"

print("Before deletion:")
print(sorted(set(item["source"] for item in load_vectors())))

result = delete_document(source)

if result:
    print("\nDocument deleted successfully!")
else:
    print("\nDocument not found!")

print("\nAfter deletion:")
print(sorted(set(item["source"] for item in load_vectors())))