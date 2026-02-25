from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.embeddings import create_embedding
from app.database import get_db
from app.chroma import collection
from app.models import Video

router = APIRouter()

@router.get("/search/")
def search_videos(query: str, db: Session = Depends(get_db)):
    query_embedding = create_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=5,
    )

    video_ids = [int(id) for id in results["ids"][0] if id is not None]
    videos = db.query(Video).filter(Video.id.in_(video_ids)).all()

    return videos

@router.get("/searchBySelf/{video_id}")
def search_by_video_id(video_id: int, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        return {"error": "Video not found"}
    return video

@router.get("/allvideos/")
def get_all_videos(skip: int = 0, limit: int = 5, db: Session = Depends(get_db)):
    videos = db.query(Video).offset(skip).limit(limit).all()
    return videos