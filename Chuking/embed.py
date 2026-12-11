"""
Step: embed the course chunks and store them in Qdrant, then run a test search.

Install first:
    pip install qdrant-client sentence-transformers

Input: chunks.json (created by load_and_chunk_catalog.py)
"""
import json
from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

COLLECTION = "courses"
MODEL_NAME = "BAAI/bge-small-en-v1.5"   # small, runs fine on CPU, 384 dimensions
VECTOR_SIZE = 384

# ---------- 1. Load chunks ----------
chunks = json.loads(Path("C:\\Learn_Python\\Chuking\\chunks.json").read_text(encoding="utf-8"))
print(f"Loaded {len(chunks)} chunks")

# ---------- 2. Embed ----------
model = SentenceTransformer(MODEL_NAME)
texts = [c["text"] for c in chunks]
vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

# ---------- 3. Store in Qdrant ----------
# Local mode: saves to a folder, no server needed. (Use ":memory:" for a throwaway test.)
client = QdrantClient(path="qdrant_data")

if client.collection_exists(COLLECTION):
    client.delete_collection(COLLECTION)

client.create_collection(
    collection_name=COLLECTION,
    vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
)

points = [
    PointStruct(
        id=i,                                   # Qdrant ids must be int or UUID
        vector=vec.tolist(),
        payload={"course_id": c["id"], "text": c["text"], **c["metadata"]},
    )
    for i, (c, vec) in enumerate(zip(chunks, vectors))
]
client.upsert(collection_name=COLLECTION, points=points)
print(f"Stored {len(points)} points in '{COLLECTION}'")


# ---------- 4. Search ----------
def search(query: str, top_k: int = 3):
    # bge models work better with this prefix on the *query* (not on the documents)
    prefix = "Represent this sentence for searching relevant passages: "
    qvec = model.encode(prefix + query, normalize_embeddings=True).tolist()
    result = client.query_points(collection_name=COLLECTION, query=qvec, limit=top_k)
    return result.points


for q in ["I need to learn containers", "build an LLM app with my own documents", "cloud certification"]:
    print(f"\nQuery: {q}")
    for p in search(q):
        print(f"  {p.score:.3f}  {p.payload['title']}  ({p.payload['level']})")