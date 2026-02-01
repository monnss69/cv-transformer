from fastapi import FastAPI, Depends
from src.database import db_manager
from contextlib import asynccontextmanager
from src.routes.resume import router as resume_router
from src.routes.user import router as user_router
from src.utils.dependencies import check_auth_status


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db_manager.init_db()
    yield
    await db_manager.close()


auth_dependency = Depends(check_auth_status)

app = FastAPI(lifespan=lifespan)
app.include_router(resume_router, dependencies=[auth_dependency])
app.include_router(user_router)
