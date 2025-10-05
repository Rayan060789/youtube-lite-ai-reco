
from pydantic import BaseModel, Field
from typing import List, Optional

class Signup(BaseModel):
    email: str
    password: str

class Login(BaseModel):
    email: str
    password: str

class VideoIn(BaseModel):
    title: str = Field(max_length=200)
    description: str = Field(max_length=2000)
    tags: List[str] = []

class VideoOut(BaseModel):
    id: int
    title: str
    description: str
    tags: list
    author_id: int

class InteractionIn(BaseModel):
    user_id: int
    video_id: int
    kind: str  # view|like|dismiss

class RankedVideo(BaseModel):
    id: int
    title: str
    score: float
