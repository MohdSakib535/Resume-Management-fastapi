# Project Summary

## Overview
- FastAPI application exposing user, authentication, resume management, seeding utilities, and Elasticsearch-powered search.
- SQLAlchemy ORM with PostgreSQL; tables are automatically created at app startup.
- Optional Elasticsearch indexing and Kibana for exploring indexed resume documents.

## Tech Stack
- API: FastAPI, Pydantic
- Database: PostgreSQL, SQLAlchemy 2.x (psycopg2)
- Search: Elasticsearch client, optional Kibana
- Auth: JWT bearer (email + password)

## Environment
- Database URL is read from `.env` via `python-dotenv`.
  - Example (macOS/Windows): `DATABASE_URL=postgresql+psycopg2://postgres:admin@host.docker.internal:5432/assignment`
- Elasticsearch settings (optional):
  - `ELASTICSEARCH_URL` (default `http://elasticsearch:9200`)
  - `ELASTICSEARCH_INDEX` (default `resumes`)

## Database Layer
- Session and Base: `app/database/session.py`
- Models: `app/database/models.py`
  - `users`, `resumes`, `educations`, `work_experiences`, `skills`, `resume_skills` (many-to-many), `search_logs`.
- Auto-create tables: `app/main.py` uses FastAPI lifespan to call `Base.metadata.create_all(bind=engine)` before serving requests.

## Routes

### Users (`/users`)
- POST `/users/create` — Create a user
- GET `/users/all` — List all users
- GET `/users/{user_id}` — Get user by ID

### Auth (`/auth`)
- POST `/auth/login` — Email + password login, returns JWT access token

### Resume (`/resume`)
- POST `/resume/create` — Create a resume (requires bearer auth)
- PUT `/resume/update/{resume_id}` — Update resume (requires bearer auth)
- DELETE `/resume/delete/{resume_id}` — Delete resume (owner-only, requires bearer auth)
- GET `/resume/all-details` — List resumes with relations (user, education, experience, skills)
- GET `/resume/skills` — Resumes with skill names
- GET `/resume/experience` — Resumes with experiences
- GET `/resume/education` — Resumes with educations
- GET `/resume/search` — Filtered DB search by `skill`, `degree`, `company`, `role`, `email`, `end_year`

### Seeder (`/seed`)
- POST `/seed/run?count=N` — Insert demo users and resumes (educations, experiences, skills)

### Elasticsearch (`/es`)
- GET `/es/health` — Cluster info
- POST `/es/reindex` — Index all resumes into Elasticsearch
- POST `/es/index/{resume_id}` — Index a single resume by ID
- DELETE `/es/index/{resume_id}` — Delete a single indexed document by ID
- GET `/es/search?q=...&size=...` — Full-text search across resumes (skills, roles, companies, education, etc.)

## Elasticsearch & Kibana
- Client and index management: `app/services/elasticsearch_client.py`
  - `ensure_index()` creates the `resumes` index with analyzers and mappings if it doesn’t exist.
- Indexing and search logic: `app/views/elasticsearch_view.py`
  - Converts resume ORM objects to ES documents.
  - Supports bulk reindex, single document index, delete, and search.
  - Logs searches in the `search_logs` table (query text, results count, took ms).
- Kibana (optional):
  - Start Elasticsearch and Kibana services (uncomment in `docker-compose.yml`).
  - Access Kibana at `http://localhost:5601` and create a data view on the `resumes` index to visualize/search documents.

## Running with Docker
- Build and run: `docker compose build fastapi_app && docker compose up -d fastapi_app`
- Swagger UI: `http://localhost:8000/docs`
- Ensure your local PostgreSQL is reachable from the container:
  - macOS/Windows: use `host.docker.internal` in `DATABASE_URL`.
  - Linux: use your host IP or run a Postgres container in the same Docker network and reference it by service name.
- Seed demo data: `POST http://localhost:8000/seed/run` (then inspect in pgAdmin or via SQL).

## Troubleshooting
- Missing tables / relation errors: verify `DATABASE_URL` and that Postgres is running; restarting the container will re-trigger table creation at startup.
- Elasticsearch connection issues: ensure the ES service is running and `ELASTICSEARCH_URL` points to the correct host/port.
- pgAdmin visibility: connect pgAdmin to the same Postgres instance and database (`assignment` in the example) and refresh the `public` schema tables.
