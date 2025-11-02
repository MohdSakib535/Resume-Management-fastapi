import os
from typing import Optional

from elasticsearch import Elasticsearch


ES_URL = os.getenv("ELASTICSEARCH_URL", "http://elasticsearch:9200")
INDEX_NAME = os.getenv("ELASTICSEARCH_INDEX", "resumes")

_client: Optional[Elasticsearch] = None


def get_client() -> Elasticsearch:
    global _client
    if _client is None:
        # Basic client; security disabled in docker-compose
        _client = Elasticsearch(ES_URL, request_timeout=10)
    return _client


def ensure_index() -> None:
    es = get_client()
    exists = es.indices.exists(index=INDEX_NAME)
    if not exists:
        es.indices.create(
            index=INDEX_NAME,
            settings={
                "number_of_shards": 1,
                "number_of_replicas": 0,
                "analysis": {
                    "analyzer": {
                        "folding": {
                            "tokenizer": "standard",
                            "filter": ["lowercase", "asciifolding"]
                        }
                    }
                }
            },
            mappings={
                "properties": {
                    "full_name": {"type": "text", "analyzer": "folding", "fields": {"keyword": {"type": "keyword"}}},
                    "email": {"type": "keyword"},
                    "phone": {"type": "keyword"},
                    "linkedin_url": {"type": "keyword"},
                    "skills": {"type": "text", "analyzer": "folding", "fields": {"keyword": {"type": "keyword"}}},
                    "experience_companies": {"type": "text", "analyzer": "folding"},
                    "experience_roles": {"type": "text", "analyzer": "folding"},
                    "education_degrees": {"type": "text", "analyzer": "folding"},
                    "education_institutions": {"type": "text", "analyzer": "folding"},
                    "created_at": {"type": "date"},
                    "updated_at": {"type": "date"}
                }
            }
        )

