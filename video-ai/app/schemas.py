from pydantic import BaseModel

from pydantic import BaseModel

class VideoCreate(BaseModel):
    title: str
    description: str
    link: str

class VideoResponse(VideoCreate):
    id: int

    class Config:
        from_attributes = True