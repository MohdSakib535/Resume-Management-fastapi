from typing import Any, Dict, List
from datetime import datetime

from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from elasticsearch import helpers

from app.services.elasticsearch_client import get_client, ensure_index, INDEX_NAME
from app.database.models import Resume, WorkExperience, Education, Skill, SearchLog


def _resume_to_doc(resume: Resume) -> Dict[str, Any]:
    return {
        "id": resume.id,
        "full_name": resume.full_name,
        "email": resume.email,
        "phone": resume.phone,
        "linkedin_url": resume.linkedin_url,
        "skills": [s.name for s in resume.skills],
        "experience_companies": [e.company for e in resume.experiences],
        "experience_roles": [e.role for e in resume.experiences],
        "education_degrees": [e.degree for e in resume.educations],
        "education_institutions": [e.institution for e in resume.educations],
        "created_at": resume.created_at.isoformat() if resume.created_at else None,
        "updated_at": resume.updated_at.isoformat() if resume.updated_at else None,
    }


def es_health_view() -> Dict[str, Any]:
    es = get_client()
    info = es.info()
    return {"name": info.get("name"), "cluster_name": info.get("cluster_name"), "version": info.get("version", {})}


def index_one_resume_view(db: Session, resume_id: int) -> Dict[str, Any]:
    ensure_index()
    resume = (
        db.query(Resume)
        .options(
            joinedload(Resume.educations),
            joinedload(Resume.experiences),
            joinedload(Resume.skills),
        )
        .filter(Resume.id == resume_id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    doc = _resume_to_doc(resume)
    es = get_client()
    es.index(index=INDEX_NAME, id=str(resume.id), document=doc, refresh=True)
    return {"indexed": 1, "id": resume.id}


def reindex_all_resumes_view(db: Session) -> Dict[str, Any]:
    ensure_index()
    resumes: List[Resume] = (
        db.query(Resume)
        .options(
            joinedload(Resume.educations),
            joinedload(Resume.experiences),
            joinedload(Resume.skills),
        )
        .all()
    )
    es = get_client()
    actions = (
        {
            "_op_type": "index",
            "_index": INDEX_NAME,
            "_id": str(r.id),
            "_source": _resume_to_doc(r),
        }
        for r in resumes
    )
    helpers.bulk(es, actions)
    es.indices.refresh(index=INDEX_NAME)
    return {"indexed": len(resumes)}


def delete_indexed_resume_view(resume_id: int) -> Dict[str, Any]:
    es = get_client()
    es.delete(index=INDEX_NAME, id=str(resume_id), ignore=[404], refresh=True)
    return {"deleted": True, "id": resume_id}


def search_resumes_es_view(db: Session, q: str, size: int = 25) -> Dict[str, Any]:
    ensure_index()
    es = get_client()

    query = {
        "bool": {
            "should": [
                {"multi_match": {
                    "query": q,
                    "fields": [
                        "full_name^3",
                        "skills^2",
                        "experience_roles^2",
                        "experience_companies",
                        "education_degrees",
                        "education_institutions",
                        "email",
                        "phone",
                    ],
                    "type": "best_fields"
                }}
            ]
        }
    }

    start = datetime.now()
    resp = es.search(index=INDEX_NAME, query=query, size=size, track_total_hits=True)
    took_ms = resp.get("took", 0)
    total = resp.get("hits", {}).get("total", {}).get("value", 0)
    hits = resp.get("hits", {}).get("hits", [])

    # Log the search
    log = SearchLog(query=q, results_count=total, took_ms=took_ms)
    db.add(log)
    db.commit()

    results = [
        {
            "id": h.get("_id"),
            "score": h.get("_score"),
            "source": h.get("_source", {}),
        }
        for h in hits
    ]
    return {"query": q, "total": total, "took_ms": took_ms, "results": results}

