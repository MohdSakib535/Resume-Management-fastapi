from fastapi import FastAPI
from app.routing.users import user_router
# from app.routing.post import blog_router
from app.routing.authentication import auth_router
from app.routing.resume import resume_router
from app.routing.elastic import es_router
from app.routing.seed import seed_router
from app.database.session import Base, engine
from app.database import models  # noqa: F401 ensures models are imported so metadata knows tables
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables before the app starts serving
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)


app.include_router(user_router)
# app.include_router(blog_router)
app.include_router(auth_router)
app.include_router(resume_router)
app.include_router(es_router)
app.include_router(seed_router)


"""Database tables are now created during lifespan startup."""
