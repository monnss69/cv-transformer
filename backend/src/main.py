from fastapi import FastAPI
from .database import db_manager
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db_manager.init_db()
    yield
    await db_manager.close()


app = FastAPI(lifespan=lifespan)
