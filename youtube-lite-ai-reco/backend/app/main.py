
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import select
from passlib.hash import bcrypt
from datetime import timedelta, datetime
from jose import jwt
from typing import List

from .db import init_db, get_session
from .models import User, Video, Interaction
from .schemas import Signup, Login, VideoIn, VideoOut, InteractionIn, RankedVideo
from .reco import rank_for_user
from sqlmodel import Session

SECRET = "change-me"
ALGO = "HS256"

app = FastAPI(title="YouTube-Lite API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_start():
    init_db()

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.post("/auth/signup")
def signup(body: Signup):
    with get_session() as s:
        if s.exec(select(User).where(User.email==body.email)).first():
            raise HTTPException(400, "email exists")
        u = User(email=body.email, password_hash=bcrypt.hash(body.password))
        s.add(u); s.commit(); s.refresh(u)
        return {"id": u.id}

@app.post("/auth/login")
def login(body: Login):
    with get_session() as s:
        u = s.exec(select(User).where(User.email==body.email)).first()
        if not u or not bcrypt.verify(body.password, u.password_hash):
            raise HTTPException(401, "invalid credentials")
        token = jwt.encode({"sub": u.id, "exp": datetime.utcnow()+timedelta(hours=12)}, SECRET, algorithm=ALGO)
        return {"token": token, "user_id": u.id}

@app.post("/videos", response_model=VideoOut)
def create_video(body: VideoIn, user_id: int):
    with get_session() as s:
        v = Video(title=body.title, description=body.description, tags=",".join(body.tags), author_id=user_id)
        s.add(v); s.commit(); s.refresh(v)
        return VideoOut(id=v.id, title=v.title, description=v.description, tags=body.tags, author_id=v.author_id)

@app.get("/videos/{vid}", response_model=VideoOut)
def get_video(vid: int):
    with get_session() as s:
        v = s.get(Video, vid)
        if not v: raise HTTPException(404, "not found")
        return VideoOut(id=v.id, title=v.title, description=v.description, tags=v.tags.split(",") if v.tags else [], author_id=v.author_id)

@app.get("/search")
def search(q: str):
    # naive search: LIKE title/description/tags
    with get_session() as s:
        rows = s.exec(select(Video).where(Video.title.contains(q) | Video.description.contains(q) | Video.tags.contains(q))).all()
        return [{"id": v.id, "title": v.title} for v in rows]

@app.post("/interactions")
def interact(body: InteractionIn):
    if body.kind not in ("view","like","dismiss"):
        raise HTTPException(400, "bad kind")
    with get_session() as s:
        it = Interaction(user_id=body.user_id, video_id=body.video_id, kind=body.kind)
        s.add(it); s.commit(); s.refresh(it)
        return {"id": it.id}

@app.get("/feed/personalized", response_model=List[RankedVideo])
def feed(user_id: int, alpha: float = 0.7):
    ranked = rank_for_user(user_id=user_id, alpha=alpha, topk=20)
    return [RankedVideo(**r) for r in ranked]
