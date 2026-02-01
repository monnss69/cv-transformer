from typing import Any
from src.models.resume import ResumeModel
from azure.cosmos.aio import ContainerProxy
from azure.cosmos.exceptions import CosmosHttpResponseError, CosmosResourceNotFoundError


async def create_resume(data: ResumeModel, container: ContainerProxy) -> None:
    try:
        _ = await container.create_item(data.model_dump(), no_response=True)
    except CosmosHttpResponseError as e:
        # TODO: Add a global logger
        raise ValueError(f"Error creating resume {e}")


async def list_resumes(user_id: str, container: ContainerProxy) -> list[ResumeModel]:
    try:
        items = container.query_items(
            query="SELECT * FROM c WHERE c.user_id = @user_id",
            parameters=[{"name": "@user_id", "value": user_id}],
        )
        resumes: list[ResumeModel] = []
        async for item in items:
            resumes.append(ResumeModel.model_validate(item))
        return resumes
    except CosmosHttpResponseError as e:
        # TODO: Add a global logger
        raise ValueError(f"Error listing resumes {e}")


async def get_resume(
    resume_id: str, user_id: str, container: ContainerProxy
) -> ResumeModel | None:
    try:
        item = await container.read_item(item=resume_id, partition_key=user_id)
        return ResumeModel.model_validate(item)
    except CosmosResourceNotFoundError:
        return None
    except CosmosHttpResponseError as e:
        # TODO: Add a global logger
        raise ValueError(f"Error getting resume {e}")


async def patch_resume(
    resume_id: str,
    user_id: str,
    patch_ops: list[dict[str, Any]],
    container: ContainerProxy,
) -> bool:
    try:
        await container.patch_item(
            item=resume_id, partition_key=user_id, patch_operations=patch_ops
        )
        return True
    except CosmosResourceNotFoundError:
        return False
    except CosmosHttpResponseError as e:
        # TODO: Add a global logger
        raise ValueError(f"Error patching resume {e}")


async def delete_resume(
    resume_id: str, user_id: str, container: ContainerProxy
) -> bool:
    try:
        await container.delete_item(item=resume_id, partition_key=user_id)
        return True
    except CosmosResourceNotFoundError:
        return False
    except CosmosHttpResponseError as e:
        # TODO: Add a global logger
        raise ValueError(f"Error deleting resume {e}")
