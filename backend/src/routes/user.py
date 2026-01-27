from fastapi import APIRouter, Depends, HTTPException, Response, status
from azure.cosmos.aio import ContainerProxy
from dataaccess.user import (
    change_password,
    create_user,
    delete_user,
    get_user,
    patch_user,
)
from models.user import (
    UserChangePasswordRequest,
    UserPatchRequest,
    UserRegisterRequest,
    UserRegisterResponse,
    UserResponse,
    UserModel,
)
from utils.dependencies import get_user_container

router = APIRouter(prefix="/user")


@router.post(
    "/register",
    response_model=UserRegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_user_(
    req: UserRegisterRequest,
    user_container: ContainerProxy = Depends(get_user_container),
):
    user_model = UserModel.from_register_req(req=req)
    try:
        await create_user(user_model, user_container)
    except NotImplementedError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating user: {e}",
        )
    return UserRegisterResponse(**user_model.model_dump())


# TODO: Guard it so that only authenticated user can see it
@router.get("/{user_id}", response_model=UserResponse)
async def get_user_(
    user_id: str,
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        user = await get_user(user_id=user_id, container=user_container)
    except NotImplementedError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting user: {e}",
        )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return UserResponse(**user.model_dump())


# TODO: Guard it so that only authenticated user can use it
@router.post("/{user_id}/change_password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password_(
    req: UserChangePasswordRequest,
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        updated = await change_password(
            user_id=str(req.user_id),
            old_password=req.old_password,
            new_password=req.new_password,
            container=user_container,
        )
    except NotImplementedError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error changing password: {e}",
        )
    if not updated:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# TODO: Guard it so that only authenticated user can see it
@router.patch("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def patch_user_(
    user_id: str,
    req: UserPatchRequest,
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        user = await get_user(user_id=user_id, container=user_container)
    except NotImplementedError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting user: {e}",
        )
    if user is None:
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    patch_ops = user.generate_patch_diff(req)
    try:
        updated = await patch_user(
            user_id=user_id, patch_ops=patch_ops, container=user_container
        )
    except NotImplementedError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error patching user: {e}",
        )
    if not updated:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# TODO: Guard it so that only authenticated user can see it
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_(
    user_id: str,
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        deleted = await delete_user(user_id=user_id, container=user_container)
    except NotImplementedError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting user: {e}",
        )
    if not deleted:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
