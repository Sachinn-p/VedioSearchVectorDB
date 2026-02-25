from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from app.routes import search, video
from app.database import engine, Base, SessionLocal
from app import models  # noqa: F401 — ensures models are registered before create_all
from app.models import Video
from app.embeddings import create_embedding
from app.chroma import collection


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create schema and tables on startup
    with engine.connect() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS video_app"))
        conn.commit()
    Base.metadata.create_all(bind=engine)

    # Sync PostgreSQL videos into ChromaDB if collection is empty
    if collection.count() == 0:
        db = SessionLocal()
        try:
            videos = db.query(Video).all()
            for v in videos:
                text_to_embed = v.description or v.title
                embedding = create_embedding(text_to_embed)
                collection.add(
                    ids=[str(v.id)],
                    embeddings=[embedding],
                    metadatas=[{"title": v.title, "link": v.link}],
                )
            print(f"Synced {len(videos)} videos into ChromaDB")
        finally:
            db.close()
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(video.router, prefix="/api/videos")
app.include_router(search.router, prefix="/api/search")
