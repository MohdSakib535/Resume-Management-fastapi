from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.views.seed_view import seed_data_view


seed_router = APIRouter(
    prefix="/seed",
    tags=["Seeder"],
)


@seed_router.post("/run", status_code=status.HTTP_201_CREATED)
def run_seed(count: int = Query(10, ge=1, le=1000), db: Session = Depends(get_db)):
    """Insert 'count' demo users and resumes with related data."""
    return seed_data_view(db, count=count)

