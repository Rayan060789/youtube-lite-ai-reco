
from typing import List, Tuple, Dict
from sqlmodel import select
from .models import Video, Interaction
from .db import get_session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def _all_videos(session):
    return session.exec(select(Video)).all()

def _user_liked_video_ids(session, user_id: int) -> List[int]:
    rows = session.exec(select(Interaction).where(Interaction.user_id==user_id, Interaction.kind=='like')).all()
    return [r.video_id for r in rows]

def _content_vectors(videos: List[Video]):
    docs = [f"{v.title} {v.description} {v.tags}" for v in videos]
    vec = TfidfVectorizer(max_features=5000)
    X = vec.fit_transform(docs)
    return vec, X

def _user_profile_vector(vec, X, liked_idx: List[int]):
    if not liked_idx:
        return None
    prof = np.asarray(X[liked_idx].mean(axis=0))
    return prof

def _cf_scores(session, user_id: int) -> Dict[int, float]:
    # naive co-occurrence CF: for each liked video, boost videos liked by other users who also liked it
    liked = _user_liked_video_ids(session, user_id)
    if not liked:
        return {}
    rows = session.exec(select(Interaction)).all()
    by_user = {}
    for r in rows:
        by_user.setdefault(r.user_id, set()).add((r.video_id, r.kind))
    # find peers: share at least one 'like'
    peers = [u for u, items in by_user.items() if any(v in [vid for vid,k in items if k=='like'] for v in liked) and u != user_id]
    score = {}
    for peer in peers:
        for vid, kind in by_user[peer]:
            if kind=='like' and vid not in liked:
                score[vid] = score.get(vid, 0.0) + 1.0
    if not score:
        return {}
    # normalize
    m = max(score.values())
    return {k: v/m for k,v in score.items()}

def rank_for_user(user_id: int, alpha: float = 0.7, topk: int = 20):
    with get_session() as session:
        videos = _all_videos(session)
        if not videos:
            return []
        vec, X = _content_vectors(videos)
        liked_ids = _user_liked_video_ids(session, user_id)
        liked_idx = [i for i,v in enumerate(videos) if v.id in liked_ids]
        profile = _user_profile_vector(vec, X, liked_idx)

        content_scores = {}
        if profile is not None:
            sims = cosine_similarity(profile, X).flatten()
            for i,v in enumerate(videos):
                content_scores[v.id] = float(sims[i])

        cf = _cf_scores(session, user_id)

        # hybrid
        scores = {}
        for v in videos:
            cs = content_scores.get(v.id, 0.0)
            cfs = cf.get(v.id, 0.0)
            score = alpha*cs + (1-alpha)*cfs
            scores[v.id] = score

        ranked = sorted(((vid, s) for vid,s in scores.items()), key=lambda x: x[1], reverse=True)
        out = []
        for vid, s in ranked[:topk]:
            video = next(v for v in videos if v.id==vid)
            out.append({"id": video.id, "title": video.title, "score": round(float(s), 4)})
        return out
