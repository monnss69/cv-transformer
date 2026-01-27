from typing import Any
from azure.cosmos.aio import ContainerProxy
from models.user import UserModel


async def create_user(data: UserModel, container: ContainerProxy) -> None:
    raise NotImplementedError("create_user is not implemented")


async def get_user(user_id: str, container: ContainerProxy) -> UserModel | None:
    raise NotImplementedError("get_user is not implemented")


async def change_password(
    user_id: str, old_password: str, new_password: str, container: ContainerProxy
) -> bool:
    raise NotImplementedError("change_password is not implemented")


async def patch_user(
    user_id: str, patch_ops: list[dict[str, Any]], container: ContainerProxy
) -> bool:
    raise NotImplementedError("patch_user is not implemented")


async def delete_user(user_id: str, container: ContainerProxy) -> bool:
    raise NotImplementedError("delete_user is not implemented")
