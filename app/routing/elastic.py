from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.views.elasticsearch_view import (
    es_health_view,
    reindex_all_resumes_view,
    index_one_resume_view,
    delete_indexed_resume_view,
    search_resumes_es_view,
)


es_router = APIRouter(
    prefix="/es",
    tags=["Elasticsearch"],
)


@es_router.get("/health", status_code=status.HTTP_200_OK)
def es_health():
    return es_health_view()


@es_router.post("/reindex", status_code=status.HTTP_200_OK)
def reindex_all(db: Session = Depends(get_db)):
    return reindex_all_resumes_view(db)


@es_router.post("/index/{resume_id}", status_code=status.HTTP_201_CREATED)
def index_one(resume_id: int, db: Session = Depends(get_db)):
    return index_one_resume_view(db, resume_id)


@es_router.delete("/index/{resume_id}", status_code=status.HTTP_200_OK)
def delete_one(resume_id: int):
    return delete_indexed_resume_view(resume_id)


@es_router.get("/search", status_code=status.HTTP_200_OK)
def search(q: str = Query(..., description="Search text"), size: int = Query(25, ge=1, le=100), db: Session = Depends(get_db)):
    return search_resumes_es_view(db, q=q, size=size)

