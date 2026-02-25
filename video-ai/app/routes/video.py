from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Video
from app.schemas import VideoCreate
from app.embeddings import create_embedding
from app.chroma import collection

router = APIRouter()

@router.post("/")
def create_video(video: VideoCreate, db: Session = Depends(get_db)):
    db_video = Video(title=video.title, description=video.description, link=video.link)
    db.add(db_video)
    db.commit()
    db.refresh(db_video)

    embedding = create_embedding(video.description)
    collection.add(
        ids=[str(db_video.id)],
        embeddings=[embedding],
        metadatas=[{"title": video.title, "link": video.link}],
    )

    return db_video
