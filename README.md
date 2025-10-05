[README.md](https://github.com/user-attachments/files/22705106/README.md)

# YouTube‑Lite — AI‑Driven Recommendations & Community Platform

Full‑stack system that ingests video metadata and user interactions, computes **hybrid recommendations** (content‑based + collaborative filtering), and serves a **personalized feed**. Built to demonstrate **large‑scale system design**, **applied AI**, **full‑stack development**, **observability**, and **accessibility**.

---

## Objectives
- End‑to‑end product slice: **backend APIs**, **recommendation service**, **web UI**, **persistence**, and **analytics hooks**.
- AI depth without heavy infra: **TF‑IDF + cosine similarity** for content signals and **implicit matrix** for collaborative signals.
- Practical engineering: **clean interfaces**, **tests**, **performance notes**, **a11y**, **security controls**, and **deployment**.

---

## Architecture
```
[Web (React+TS)]  ⇄  [FastAPI Backend]  ⇄  [SQLite/SQLModel]  +  [Reco Engine]
         |                     |                    |              |
         |             REST: /auth, /videos, /feed  |              |
         |                     |                    └── stores user, video, interactions
         |                     └── trains & serves hybrid ranker (content + CF)
         └── a11y-first UI: keyboard nav, ARIA roles, reduced motion
```
**Future‑ready upgrades:** swap SQLite→Postgres, add Kafka for interaction events, async workers for feature pipelines, and a vector DB for embeddings.

---

## Tech Stack
- **Backend**: FastAPI, SQLModel (SQLite), scikit‑learn (TF‑IDF), NumPy
- **Frontend**: React + TypeScript (Vite), Fetch API
- **Testing**: pytest, requests
- **Packaging**: Docker Compose
- **Observability**: structured logs, request timing, simple analytics hooks

---

## Getting Started

### Backend
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# run API
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
# open the printed localhost URL
```

### Quick Data Load (seed)
- Open the web app → Sign in → Upload a few sample “videos” (title + description + tags).
- Click around (Like/Dislike) to create interaction signals.
- Visit **Home** to see **Personalized Feed** populate.

---

## Key Endpoints (Backend)
- `POST /auth/signup` — create user
- `POST /auth/login` — fetch a session token (demo JWT)
- `POST /videos` — create video metadata `{title, description, tags}`
- `GET /videos/{id}` — fetch video details
- `POST /interactions` — `{user_id, video_id, type: 'like'|'view'|'dismiss'}`
- `GET /feed/personalized?user_id=...` — ranked list (hybrid recommender)
- `GET /search?q=...` — TF‑IDF text search across title/description/tags
- `GET /healthz` — readiness probe

---

## Recommendation Design (Hybrid)
1) **Content‑based**: TF‑IDF vectorization on `title + description + tags` → cosine similarity with user profile vector (sum of liked videos).  
2) **Collaborative filtering (implicit)**: simple co‑occurrence signals from interactions (users who liked X also liked Y).  
3) **Hybrid rank**: `score = α * content_score + (1-α) * cf_score` with diversity penalty and freshness boost.

**Note:** This repository includes a lightweight, explainable baseline. Swapping in transformer embeddings or matrix factorization is straightforward.

---

## Data Model
- **User**(id, email, password_hash, created_at)
- **Video**(id, title, description, tags, author_id, created_at)
- **Interaction**(id, user_id, video_id, kind['view','like','dismiss'], ts)

---

## Accessibility (a11y)
- Keyboard‑navigable components, ARIA roles, visible focus states
- Captions/alt text fields on video metadata forms
- Motion‑reduced transitions (prefers‑reduced‑motion)

---

## Security
- JWT‑style demo token, password hashing, CORS restricted to dev origins
- Input validation and length caps, rate‑limit hook (extend with a proxy)
- Avoids secret sprawl (uses .env, not committed)

---

## Testing
```bash
cd backend && pytest -q
```
Tests include: healthcheck, create/fetch video, and basic recommendation flow.

---

## Performance Notes
- Pre‑compute TF‑IDF on video corpus; cache user profile vectors
- Batch updates for interactions; debounce re‑training
- Add indexes for search fields; migrate to Postgres for scale

---

## Deployment
```bash
docker compose -f infra/docker-compose.yml up --build
```
- `api` exposed on `8000`  
- `web` exposed on `5173`  
- Add Nginx for TLS in production.

---

## Roadmap
- Replace TF‑IDF with sentence embeddings (MiniLM) + vector DB
- Background workers (Celery / Dramatiq) for feature pipelines
- Ranking features: recency, diversity, popularity, dwell time
- Moderation hooks and abuse prevention
