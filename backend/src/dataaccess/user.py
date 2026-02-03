from typing import Any
from azure.cosmos.aio import ContainerProxy
from backend.src.utils.user import hash_password, verify_password
from src.models.user import UserModel
from azure.cosmos.exceptions import CosmosHttpResponseError, CosmosResourceNotFoundError


async def create_user(data: UserModel, container: ContainerProxy) -> str:
    try:
        item = await container.create_item(body=data.model_dump())
        return item["id"]
    except CosmosHttpResponseError as e:
        raise ValueError(f"Failed to create user: {e.message}")


async def get_user(user_id: str, container: ContainerProxy) -> UserModel | None:
    try:
        response = await container.read_item(item=user_id, partition_key=user_id)
        return UserModel(**response)
    except CosmosResourceNotFoundError:
        return None
    except CosmosHttpResponseError as e:
        raise ValueError(f"Failed to get user: {e.message}")


async def change_password(
    user_id: str, old_password: str, new_password: str, container: ContainerProxy
) -> bool:
    try:
        response = await container.read_item(item=user_id, partition_key=user_id)
        user_model = UserModel(**response)

        if not verify_password(old_password, user_model.salt, user_model.password):
            return False  # Old password does not match
        salt, hashed_password = hash_password(new_password)

        # Create patch operations and use it for more efficient update
        patch_ops = [
            {"op": "replace", "path": "/password", "value": hashed_password},
            {"op": "replace", "path": "/salt", "value": salt},
        ]

        await container.patch_item(
            item=user_id, partition_key=user_id, patch_operations=patch_ops
        )
        return True
    except CosmosHttpResponseError as e:
        raise ValueError(f"Failed to change password: {e.message}")


async def patch_user(
    user_id: str, patch_ops: list[dict[str, Any]], container: ContainerProxy
) -> bool:
    try:
        await container.patch_item(
            item=user_id, partition_key=user_id, patch_operations=patch_ops
        )
        return True
    except CosmosHttpResponseError as e:
        raise ValueError(f"Failed to patch user: {e.message}")


async def delete_user(user_id: str, container: ContainerProxy) -> bool:
    try:
        await container.delete_item(item=user_id, partition_key=user_id)
        return True
    except CosmosHttpResponseError as e:
        raise ValueError(f"Failed to delete user: {e.message}")
