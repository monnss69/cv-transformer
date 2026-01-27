from fastapi import FastAPI, Depends
from .database import db_manager
from contextlib import asynccontextmanager
from routes.resume import router as resume_router
from routes.user import router as user_router
from utils.dependencies import check_auth_status


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db_manager.init_db()
    yield
    await db_manager.close()


auth_dependency = Depends(check_auth_status)

app = FastAPI(lifespan=lifespan)
app.include_router(resume_router, dependencies=auth_dependency)
app.include_router(user_router)
