from fastapi import Header
from azure.cosmos.aio import ContainerProxy
from src.database import (
    db_manager,
    RESUME_CONTAINER,
    RESUME_DB,
    USER_CONTAINER,
    USER_DB,
)


async def get_resume_container() -> ContainerProxy:
    return await db_manager.get_container(
        db_name=RESUME_DB, container_name=RESUME_CONTAINER
    )


async def get_user_container() -> ContainerProxy:
    return await db_manager.get_container(
        db_name=USER_DB, container_name=USER_CONTAINER
    )


def get_authenticated_user(x_token: str = Header(...)) -> str:
    # Get the token, remove "Bearer" part
    _, _, token = x_token.partition(" ")

    # TODO: Do id extraction from token
    return token


def check_auth_status(x_token: str = Header(...)) -> bool:
    # TODO: Replace with real auth check, raise HTTPException if failed
    return True
