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

model = None
client = None


def _get_model():
    global model
    if model is None:
        model = SentenceTransformer(MODEL_NAME)
    return model


def _get_client():
    global client
    if client is None:
        client = QdrantClient(path="c:\\qdrant_data")
    return client


def index_courses():
    chunks = json.loads(
        Path(".\\ChunksData\\CourseChunks.json").read_text(encoding="utf-8")
    )
    print(f"Loaded {len(chunks)} chunks")

    texts = [chunk["text"] for chunk in chunks]
    vectors = _get_model().encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    db = _get_client()
    if db.collection_exists(COLLECTION):
        db.delete_collection(COLLECTION)

    db.create_collection(
        collection_name=COLLECTION,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )

    points = [
        PointStruct(
            id=i,
            vector=vec.tolist(),
            payload={
                "course_id": chunk["id"],
                "text": chunk["text"],
                **chunk["metadata"],
            },
        )
        for i, (chunk, vec) in enumerate(zip(chunks, vectors))
    ]
    db.upsert(collection_name=COLLECTION, points=points)
    print(f"Stored {len(points)} points in '{COLLECTION}'")


# ---------- 4. Search ----------
def search(query: str, top_k: int = 3):
    # bge models work better with this prefix on the *query* (not on the documents)
    prefix = "Represent this sentence for searching relevant passages: "
    qvec = _get_model().encode(prefix + query, normalize_embeddings=True).tolist()
    result = _get_client().query_points(
        collection_name=COLLECTION,
        query=qvec,
        limit=top_k,
    )
    return result.points


def GetCoursePredictions(query: list[str]) -> list[dict]:
    course_predictions = []
    for q in query:
        for point in search(q):
            course_predictions.append(
                {
                    "score": float(point.score),
                    "title": point.payload["title"],
                    "level": point.payload["level"],
                }
            )
    return course_predictions


if __name__ == "__main__":
    index_courses()
