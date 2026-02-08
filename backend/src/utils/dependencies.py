from fastapi import Cookie, HTTPException
from azure.cosmos.aio import ContainerProxy
from jwt import ExpiredSignatureError
from src.database import (
    db_manager,
    RESUME_CONTAINER,
    RESUME_DB,
    USER_CONTAINER,
    USER_DB,
)
from azure.cosmos.exceptions import CosmosHttpResponseError
from src.utils.user import decode_jwt_token


async def get_resume_container() -> ContainerProxy:
    return await db_manager.get_container(
        db_name=RESUME_DB, container_name=RESUME_CONTAINER
    )


async def get_user_container() -> ContainerProxy:
    return await db_manager.get_container(
        db_name=USER_DB, container_name=USER_CONTAINER
    )


def get_authenticated_user(access_token: str = Cookie(...)) -> str:
    try:
        user_id = decode_jwt_token(access_token)
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")
    except ExpiredSignatureError:
        raise HTTPException(status_code=403, detail="Access token expired")

    return user_id


async def check_auth_status(access_token: str = Cookie(...)) -> bool:
    try:
        user_id = decode_jwt_token(access_token)
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")

    user_container = await get_user_container()

    try:
        _ = await user_container.read_item(item=user_id, partition_key=user_id)
    except CosmosHttpResponseError:
        raise HTTPException(status_code=403, detail="Access denied")
    return True
