from fastapi import FastAPI, Depends
from .database import db_manager
from contextlib import asynccontextmanager
from routes.resume import router
from utils.dependencies import check_auth_status


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db_manager.init_db()
    yield
    await db_manager.close()


auth_dependency = Depends(check_auth_status)

app = FastAPI(lifespan=lifespan)
app.include_router(router, dependencies=auth_dependency)
