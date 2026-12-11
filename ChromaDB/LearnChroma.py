import hashlib
import os
import re

import numpy as np
import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings

# Set to False on your own machine to use Chroma's built-in model
# (all-MiniLM-L6-v2, downloaded automatically on first use).
USE_OFFLINE_EMBEDDINGS = os.getenv("OFFLINE", "1") == "1"


class OfflineEmbedding(EmbeddingFunction):
    """Toy bag-of-words hashing embedding. No downloads, good enough to demo Chroma."""

    def __init__(self):
        pass

    def __call__(self, input: Documents) -> Embeddings:
        out = []
        for text in input:
            vec = np.zeros(256, dtype=np.float32)
            for word in re.findall(r"[a-z0-9#+.]+", text.lower()):
                idx = int(hashlib.md5(word.encode()).hexdigest(), 16) % 256
                vec[idx] += 1.0
            norm = np.linalg.norm(vec)
            out.append(vec / norm if norm else vec)
        return out

    @staticmethod
    def name() -> str:
        return "offline_hash_embedding"

    def get_config(self):
        return {}

    @staticmethod
    def build_from_config(config):
        return OfflineEmbedding()


# Step 1: Create a persistent local client (data is saved in ./chroma_data)
client = chromadb.PersistentClient(path="d:\\chroma_data")
print("1. Client created")

# Step 2: Create (or fetch) a collection
kwargs = {"embedding_function": OfflineEmbedding()} if USE_OFFLINE_EMBEDDINGS else {}
collection = client.get_or_create_collection(name="demo_collection", **kwargs)
print("2. Collection ready:", collection.name)

# Step 3: Add documents (Chroma turns each one into an embedding vector)
collection.add(
    ids=["doc1", "doc2", "doc3", "doc4"],
    documents=[
        "Python is a popular language for AI and data science.",
        "C# and .NET are widely used for enterprise applications.",
        "Vector databases store embeddings for semantic search.",
        "Pizza is a famous Italian dish with cheese and tomato.",
    ],
    metadatas=[
        {"topic": "programming"},
        {"topic": "programming"},
        {"topic": "ai"},
        {"topic": "food"},
    ],
)
print("3. Added documents. Count =", collection.count())

# Step 4: Query (find the closest documents to the query text)
results = collection.query(query_texts=["How do vector databases store embeddings?"], n_results=2)
print("4. Query results:")
for doc_id, doc, dist in zip(results["ids"][0], results["documents"][0], results["distances"][0]):
    print(f"   {doc_id} | distance={dist:.4f} | {doc}")

# Step 5: Query with a metadata filter
filtered = collection.query(
    query_texts=["enterprise applications"],
    n_results=2,
    where={"topic": "programming"},
)
print("5. Filtered query (topic=programming):")
for doc_id, doc in zip(filtered["ids"][0], filtered["documents"][0]):
    print(f"   {doc_id} | {doc}")

# Step 6: Get items by id
got = collection.get(ids=["doc1"])
print("6. Get doc1:", got["documents"])

# Step 7: Update a document
collection.update(
    ids=["doc4"],
    documents=["Biryani is a famous Hyderabadi rice dish."],
    metadatas=[{"topic": "food"}],
)
print("7. Updated doc4:", collection.get(ids=["doc4"])["documents"])

# Step 8: Delete a document
collection.delete(ids=["doc3"])
print("8. Deleted doc3. Count =", collection.count())

# Step 9: Delete the whole collection (optional cleanup)
client.delete_collection("demo_collection")
print("9. Collection deleted")