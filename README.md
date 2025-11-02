# 🚀 FastAPI Resume Management + Search

This application is a production‑ready FastAPI backend for managing user accounts and resumes, backed by PostgreSQL (system of record) and optional Elasticsearch (full‑text search). It ships with Alembic migrations, Docker Compose for local infra, a data seeder, and clear route separation.

Key goals
- Keep Postgres as the source of truth (transactions, relations, integrity).
- Add Elasticsearch as an optional, isolated search index.
- Provide a fast way to seed demo data for testing and development.

Tech stack
- FastAPI, Pydantic v2, SQLAlchemy 2
- PostgreSQL + Alembic migrations
- Elasticsearch + Kibana (optional)
- Docker Compose for local development

## 📌 Features
- User authentication & resume management
- PostgreSQL & Alembic for database migrations
- Dockerized setup for easy deployment
- API documentation with **Swagger UI** (`/docs`)
- Optional full‑text search via Elasticsearch (isolated routes)
- Seeder endpoint to generate N demo users + resumes

---

## 🧭 Architecture Overview

- `PostgreSQL` stores users, resumes, educations, experiences, skills.
- `Elasticsearch` stores a denormalized, searchable copy of resumes (names, roles, companies, degrees, skills). ES can be rebuilt from Postgres at any time.
- `Alembic` manages schema changes. One extra table `search_logs` records ES search activity.
- `Routers` are separated by feature: `users`, `auth`, `resume`, `es`, `seed`.

Data flow
- Create/Update resumes → stored in Postgres.
- Indexing to ES can be triggered via routes (`/es/*`).
- Search hits are served from ES, not Postgres, and are read‑only.

Why both Postgres and Elasticsearch?
- Postgres is the system of record for correctness and relationships.
- ES accelerates full‑text queries and relevance scoring.

---

## 📦 Project Structure (important files)

- `app/main.py` – App factory and router registration
- `app/routing/*.py` – Feature routers (`users`, `authentication`, `resume`, `elastic`, `seed`)
- `app/views/*.py` – Feature logic and DB/ES operations
- `app/database/models.py` – SQLAlchemy models (includes `SearchLog`)
- `app/database/session.py` – DB engine and session handling
- `migrations/` – Alembic migrations (schema history)
- `docker-compose.yml` – App + Postgres + (optional) Elasticsearch + Kibana
- `.env` – Environment variables
- `requirements.txt` – Python dependencies

---

## 📌 Installation & Setup

### **1️⃣ Clone the Repository**
```bash
git clone <your-repo-url>
cd <your-project-folder>
```

### **2️⃣ Create & Activate a Virtual Environment (Optional)**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### **3️⃣ Install Dependencies**
```bash
pip install -r requirements.txt
```

### **4️⃣ Configure `.env` File**
Create a `.env` file inside the project and add:

```ini
DATABASE_URL=postgresql://fastapi_user:fastapi_password@postgres_db:5432/fastapi_db
ELASTICSEARCH_URL=http://elasticsearch:9200
ELASTICSEARCH_INDEX=resumes
```



## 📌 Register PostgreSQL Server in pgAdmin  
To connect pgAdmin to the PostgreSQL database running in Docker, follow these steps:

### **1️⃣ Open pgAdmin**
- Go to **pgAdmin** in your browser:  
  👉 **[http://127.0.0.1:5050/browser/](http://127.0.0.1:5050/browser/)**
- **Log in** with the credentials from `docker-compose.yml`:
  - **Email:** `admin@example.com`
  - **Password:** `admin`

---

### **2️⃣ Register a New PostgreSQL Server**
1. In **pgAdmin**, right-click on **"Servers" → Click "Create" → "Server"**  
2. **Under the "General" tab**:
   - **Name:** `PostgreSQL-Docker` (or any name you prefer)

3. **Under the "Connection" tab**:
   - **Host name/address:** `postgres_db`  *(same as service name in `docker-compose.yml`)*
   - **Port:** `5432`
   - **Maintenance database:** `fastapi_db`
   - **Username:** `fastapi_user`
   - **Password:** `fastapi_password`
   - ✅ **Click "Save"**

---

### **3️⃣ Verify the Connection**
- If the connection is successful, you will see **PostgreSQL-Docker** listed in pgAdmin.  
- Expand the database to explore tables and schemas.

---

### **📌 Troubleshooting**
❌ **Getting a connection error?**  
✔ Ensure PostgreSQL is running inside Docker:
```bash
docker ps









---

## 📌 Running the Application with Docker

### **1️⃣ Start the Docker Containers**
```bash
docker-compose up --build -d
```
- **FastAPI runs on:** `http://localhost:8000`
- **Swagger API Docs:** `http://localhost:8000/docs`
- **PostgreSQL:** `localhost:5432`
- **pgAdmin:** `http://localhost:5050` (Login: `admin@example.com`, Password: `admin`)
- **Elasticsearch (optional):** `http://localhost:9200`
- **Kibana (optional):** `http://localhost:5601`

### **2️⃣ Apply Alembic Migrations**
```bash
   if migrations file is deleted and start from initial
      docker exec -it fastapi_app alembic revision --autogenerate -m "Initial migration"
      docker exec -it fastapi_app alembic upgrade head
   
   if migrations files is not deleted so run only upgrade cmd
      docker exec -it fastapi_app alembic upgrade head  (use this if u not delete anything)
      
    


```

If you just pulled this repo, run:

```bash
docker exec -it fastapi_app alembic upgrade head
```

### **3️⃣ Verify Database Migrations**
Enter PostgreSQL:
```bash
docker exec -it postgres_db psql -U fastapi_user -d fastapi_db
```
Then, run:
```sql
\dt;  -- List tables
SELECT * FROM alembic_version;
```

---

## 📌 API Endpoints

| **Endpoint** | **Method** | **Description** |
|-------------|-----------|-----------------|
| `/docs` | `GET` | 📜 Swagger API Documentation |
| `/users/create` | `POST` | 📝 Register a new user |
| `/users/all` | `GET` | 📝  Get all  user |
| `/users/{user_id}` | `GET` | 📝  Get particular user data with id |
| `/auth/login` | `POST` | 🔑 User login & JWT token generation |
| `/resume/create` | `POST` | 📄 Create a new resume |
| `/resume/all-details` | `GET` | 📂 Get all resumes details |
| `/resume/skills` | `GET` | 📂 Get all resumes details with skills |
| `/resume/experience` | `GET` | 📂 Get all resumes details with Experience |
| `/resume/education` | `GET` | 📂 Get all resumes details with Education |

| `/resume/update/{resume_id}` | `PUT` | ✏️ Update an existing resume |
| `/resume/delete/{resume_id}` | `DELETE` | ❌ Delete a resume |
| `/resume/search?skill=Python&role=Software Engineer` | `GET` | 🔎 Search resumes with filters |

| `/seed/run?count=50` | `POST` | 🌱 Seed database with demo data (no auth) |
| `/es/health` | `GET` | 🔎 Elasticsearch health check (no auth) |
| `/es/reindex` | `POST` | 🔎 Reindex all resumes to ES (no auth) |
| `/es/index/{resume_id}` | `POST` | 🔎 Index one resume to ES (no auth) |
| `/es/index/{resume_id}` | `DELETE` | 🔎 Delete one indexed resume (no auth) |
| `/es/search?q=...` | `GET` | 🔎 Full‑text search from ES (no auth) |

---

## 🌱 Seeding Data

Quickly generate demo users + resumes with realistic data using Faker.

Seed 50 records
```bash
curl -X POST "http://localhost:8000/seed/run?count=50"
```

What gets created per resume
- 1 user (username, email, hashed password)
- 1 resume (name, phone, LinkedIn URL)
- 1–2 educations
- 1–3 work experiences
- 3–6 skills (shared via the skills table)

Notes
- The seeder only inserts; it does not delete or de‑dup existing rows.
- Skills are reused when they already exist (unique name).

---

## 🔎 Elasticsearch Search (Optional)

Elasticsearch is optional and isolated. Keep Postgres as the source of truth.

Start services (already included in docker-compose):
- `elasticsearch` at `http://localhost:9200` (security disabled)
- `kibana` at `http://localhost:5601`

Routes (no auth)
- Health: `GET /es/health`
- Reindex all: `POST /es/reindex`
- Index one: `POST /es/index/{resume_id}`
- Delete one: `DELETE /es/index/{resume_id}`
- Search: `GET /es/search?q=python developer&size=10`

Index mapping highlights
- Full‑text on: `full_name`, `skills`, `experience_roles`, `experience_companies`, `education_degrees`, `education_institutions`
- Keyword on: `email`, `phone`, `linkedin_url`

Search logging
- Each search is recorded to `search_logs` with query, result count, and ES took ms.

Rebuild strategy
- If ES data is lost or mapping changes, just `POST /es/reindex` to rebuild from Postgres.

---

## 📊 Kibana Visualization (Optional)

Kibana helps you explore and visualize Elasticsearch data.

Create a Data View
- Open Kibana: `http://localhost:5601`
- Go to: Stack Management → Data Views → Create data view
- Name: `Resumes`
- Index pattern: `resumes` (or `resumes*`)
- Time field: `created_at`

Explore and build charts
- Discover: browse documents, filter, and query.
- Analytics → Lens: drag fields to build and save visualizations to dashboards.

Useful visuals
- Resumes over time: Date histogram on `created_at`.
- Top skills: Terms on `skills.keyword`.
- Top companies/roles: Terms on `experience_companies` / `experience_roles` (see field notes).
- Degrees distribution: Terms on `education_degrees`.

Field notes for aggregations
- Use `*.keyword` fields for Terms aggregations. Available: `skills.keyword`, and keyword-only fields like `email`, `phone`, `linkedin_url`.
- Text fields (`experience_*`, `education_*`) are optimized for search, not aggregations. Options if you need aggregations:
  - Add keyword subfields to these fields in the ES mapping and reindex (recommended).
  - Or create runtime fields in Kibana under the Data View.
  - Or enable fielddata on text fields (not recommended due to memory use).

If desired, we can extend the index mapping to include `*.keyword` subfields for experience/education arrays and update the reindex route.

---

## 🗃️ Data Model (Summary)

- `users` (id, username, email, password, created_at)
- `resumes` (id, full_name, email, phone, linkedin_url, user_id, timestamps)
- `educations` (degree, institution, years, description, resume_id)
- `work_experiences` (company, role, years, current, achievements, resume_id)
- `skills` (unique name)
- `resume_skills` (m2m linking resumes ↔ skills)
- `search_logs` (query, results_count, took_ms, created_at)

See SQLAlchemy models at `app/database/models.py`.

---

## 📌 Stopping and Removing Containers
```bash
docker-compose down -v
```


---

## 📌 Troubleshooting
❓ **Facing Alembic connection issues?**  
- Ensure `DATABASE_URL` **uses `postgres_db` instead of `localhost`**.
- Check if PostgreSQL is running:  
  ```bash
  docker ps
  ```

Elasticsearch client install fails during build
- If build fails on `elasticsearch==X.Y.Z`, use a published version (this repo pins a valid version in `requirements.txt`).

Connection refused to ES
- Wait a few seconds after `docker compose up -d` while ES initializes.
- Check health: `curl http://localhost:9200` or `GET /es/health`.

Swagger not loading
- Check logs: `docker logs fastapi_app -f`.

❓ **Cannot access Swagger UI?**  
- Ensure FastAPI is running:
  ```bash
  docker logs fastapi_app -f
  ```

---

## 📌 Contributing
- Fork this repository
- Create a feature branch (`git checkout -b feature-branch`)
- Commit your changes (`git commit -m "Add new feature"`)
- Push to GitHub (`git push origin feature-branch`)
- Open a **Pull Request (PR)** 🚀

---

## 📌 License
📜 This project is licensed under the **MIT License**.

---

## 📌 Elasticsearch Integration (New)

This project now includes an optional Elasticsearch-based search, isolated from existing functionality. No changes were made to existing routes or DB tables, except adding a new `search_logs` table to store query logs.

### Services via Docker Compose

Docker Compose adds two new services:
- `elasticsearch` (single-node, security disabled)
- `kibana`

They are networked with the FastAPI app and Postgres.

### Environment

Update `.env` (already included):

```
ELASTICSEARCH_URL=http://elasticsearch:9200
ELASTICSEARCH_INDEX=resumes
```

### Python Dependencies

`requirements.txt` includes `elasticsearch==8.15.3`. Ensure dependencies are installed in the app container.

### Database Migration

Run Alembic migrations to create the new `search_logs` table:

```
docker exec -it fastapi_app alembic upgrade head
```

### New Routes (No Authentication)

- GET `/es/health` – Elasticsearch connectivity check
- POST `/es/reindex` – Index all resumes from Postgres to Elasticsearch
- POST `/es/index/{resume_id}` – Index a single resume by ID
- DELETE `/es/index/{resume_id}` – Remove a single resume from the index
- GET `/es/search?q=TEXT&size=25` – Full-text search across names, skills, roles, companies, degrees, institutions, email, phone

### Example Usage

Index all resumes:

```
curl -X POST http://localhost:8000/es/reindex
```

Search resumes:

```
curl "http://localhost:8000/es/search?q=python developer&size=10"
```

Index a single resume:

```
curl -X POST http://localhost:8000/es/index/1
```

Delete an indexed resume:

```
curl -X DELETE http://localhost:8000/es/index/1
```

### Notes

- The Elasticsearch index is created on first use with a simple mapping optimized for full-text fields.
- Search queries are logged into the `search_logs` table.
- Existing database models and routes remain unchanged.
