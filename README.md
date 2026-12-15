# AIML

This repository contains small AI/ML demos, including a course-catalog pipeline
that prepares course data for semantic search.

## Course predictor: chunking and embedding

Run the scripts in order: **chunk the course catalog first, then embed and store
the chunks**.

### Requirements

- Python 3.10 or later
- `qdrant-client` and `sentence-transformers`

Install the pipeline dependencies:

```powershell
python -m pip install qdrant-client sentence-transformers
pip install fastapi uvicorn "psycopg[binary]"
 uvicorn api:app --host 127.0.0.1 --reload

Install the driver with `pip install "psycopg[binary]"`, 
set SUPABASE_DB_PASSWORD in enviornment variable as svTX4QIOpbrrlYNa , then run:
    python FetchEmployeeData.py

open http://127.0.0.1:8000/docs
```

### Run the pipeline

Open a terminal in the `CoursePredictor` directory:

```powershell
cd CoursePredictor
```

1. Run the chunking script. It reads `CourseData/sample_courses.json`, cleans
   and combines each course's fields into a text chunk, then writes
   `ChunksData/CourseChunks.json`.

   ```powershell
   python Chunking.py
   ```

2. After chunking completes, run the embedding script. It reads
   `ChunksData/CourseChunks.json`, generates vectors with
`BAAI/bge-small-en-v1.5` and stores them in the local Qdrant collection
named `courses`.

   ```powershell
   python Embeding.py
   ```

The embedding model is downloaded the first time it is used. Qdrant data is
stored locally at `C:\qdrant_data`. Each embedding run recreates the `courses`
collection, replacing its existing contents.

## Course prediction API

After generating the course chunks and running `python Embeding.py` once to
populate Qdrant, start the API from the `CoursePredictor` directory:

```powershell
uvicorn api:app --host 127.0.0.1 --reload
```

Send a `POST` request to `/courses/predict` with a JSON body:

```json
{"queries": ["Python", "SQL"]}
```

The response is a list of matching courses with their score, title, and level.
Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

To use a different catalog, update the input path in `Chunking.py`. Always
rerun chunking before embedding after changing the catalog.

## Other demos

`ChromaDB/LearnChroma.py` is a separate ChromaDB example. It demonstrates adding,
querying, updating, and deleting documents in a local collection.
