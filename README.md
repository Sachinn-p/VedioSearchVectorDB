# VideoSearchVectorDB

A semantic video search API built with **FastAPI**, **ChromaDB**, **PostgreSQL**, and **Ollama**. Videos are stored in PostgreSQL and their descriptions are embedded using a local Ollama model (`all-minilm:l6-v2`), enabling natural language similarity search via a vector database.

---

## Architecture

![Architecture Diagram](asserts/architecture.png)

---

## Tech Stack

| Layer | Technology |
|---|---|
| API | FastAPI 0.133+ |
| Relational DB | PostgreSQL 18 (via SQLAlchemy + psycopg2) |
| Vector DB | ChromaDB 1.5+ (persistent SQLite-backed) |
| Embeddings | Ollama (`all-minilm:l6-v2`) |
| Package Manager | uv |
| Python | 3.12 |

---

## Project Structure

```
VedioSearchVectorDB/
 video-ai/
    app/
        main.py          # FastAPI app, lifespan startup, DB init, ChromaDB sync
        database.py      # SQLAlchemy engine, session, Base
        models.py        # Video SQLAlchemy model (schema: video_app)
        schemas.py       # Pydantic schemas (VideoCreate, VideoResponse)
        embeddings.py    # Ollama embedding function
        chroma.py        # ChromaDB persistent client + collection
        routes/
            video.py     # POST /api/videos/
            search.py    # GET /api/search/search/, /allvideos/, /searchBySelf/
 visualize_embeddings.py  # 3D UMAP visualization of ChromaDB embeddings
 pyproject.toml
 uv.lock
 .python-version          # Pins Python 3.12
```

---

## Prerequisites

- [Python 3.12](https://www.python.org/downloads/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)  `pip install uv`
- [PostgreSQL 18](https://www.postgresql.org/download/)
- [Ollama](https://ollama.com/download)  running locally on port `11434`

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sachinn-p/VedioSearchVectorDB.git
cd VedioSearchVectorDB
```

### 2. Pull the embedding model

```bash
ollama pull all-minilm:l6-v2
```

### 3. Create PostgreSQL database

Connect to PostgreSQL and run:

```sql
CREATE DATABASE video_ai_db;
```

### 4. Configure database credentials

Edit `video-ai/app/database.py` and update the connection URL:

```python
DATABASE_URL = "postgresql://<user>:<password>@localhost/video_ai_db"
```

### 5. Install dependencies

```bash
uv sync
```

### 6. Activate the virtual environment

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# bash / Git Bash
source .venv/Scripts/activate
```

---

## Running the Server

```bash
python -m uvicorn app.main:app --reload --app-dir .\video-ai
```

On first startup, the app automatically:
1. Creates the `video_app` PostgreSQL schema
2. Creates the `video_app.videos` table
3. Syncs all existing videos from PostgreSQL into ChromaDB (if ChromaDB collection is empty)

API docs available at: **http://127.0.0.1:8000/docs**

---

## API Endpoints

### Add a Video

```
POST /api/videos/
```

```json
{
  "title": "How Neural Networks Work",
  "description": "AI and deep learning explained visually",
  "link": "https://www.youtube.com/watch?v=aircAruvnKk"
}
```

Stores the video in PostgreSQL and adds its description embedding to ChromaDB.

---

### Semantic Search

```
GET /api/search/search/?query=machine learning in AI
```

Embeds the query with Ollama, queries ChromaDB for top-5 similar videos, then fetches full details from PostgreSQL.

---

### Get All Videos (paginated)

```
GET /api/search/allvideos/?skip=0&limit=5
```

---

### Get Video by ID

```
GET /api/search/searchBySelf/{video_id}
```

---

## How Semantic Search Works

```
User query (text)
      
      
Ollama (all-minilm:l6-v2)
        generates 384-dim embedding
      
ChromaDB (cosine similarity search)
        returns top-5 matching video IDs
      
PostgreSQL (fetch full video records)
      
      
JSON response
```

---

## Bulk Insert Example

```bash
videos=(
  '{"title":"How Neural Networks Work","description":"AI and deep learning explained visually","link":"https://www.youtube.com/watch?v=aircAruvnKk"}'
  '{"title":"What is Artificial Intelligence","description":"Beginner friendly AI explanation","link":"https://www.youtube.com/watch?v=2ePf9rue1Ao"}'
  '{"title":"Space Exploration Documentary","description":"Journey through the universe and galaxies","link":"https://www.youtube.com/watch?v=libKVRa01L8"}'
)

for body in "${videos[@]}"; do
  curl -s -X POST 'http://127.0.0.1:8000/api/videos/' \
    -H 'Content-Type: application/json' \
    -d "$body"
done
```

---

## 3D Embedding Visualization

Visualize all video embeddings in an interactive 3D UMAP plot:

```bash
uv add umap-learn plotly
python visualize_embeddings.py
```

![3D UMAP Visualization](asserts/visualization.png)

Opens a browser with an interactive 3D scatter plot  hover over each point to see the title, ID, and link. Semantically similar videos cluster together.

---

## Database — pgAdmin View

![pgAdmin Videos Table](asserts/pgadmin.png)

---

## ChromaDB Persistence

Embeddings are persisted to `./chroma_data/` (SQLite WAL mode). This directory is excluded from git via `.gitignore`. On a fresh clone, embeddings are automatically re-generated from PostgreSQL on first startup.

---

## Environment Notes

- `.python-version` pins Python to `3.12`  required because ChromaDB's internal `pydantic.v1` is incompatible with Python 3.14+
- `pyproject.toml` constrains `requires-python = ">=3.12,<3.14"` for the same reason
- Commit `uv.lock` to git to ensure reproducible installs across all environments
