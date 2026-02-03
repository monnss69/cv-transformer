from fastapi import APIRouter, Depends, HTTPException, Response, status
from azure.cosmos.aio import ContainerProxy
from src.dataaccess.user import (
    change_password,
    create_user,
    delete_user,
    get_user,
    patch_user,
)
from src.models.user import (
    UserChangePasswordRequest,
    UserLoginRequest,
    UserPatchRequest,
    UserRegisterRequest,
    UserRegisterResponse,
    UserResponse,
    UserModel,
)
from src.utils.dependencies import get_user_container, get_authenticated_user
from src.utils.user import (
    create_refresh_token,
    hash_password,
    create_jwt_access_token,
    verify_password,
)

router = APIRouter(prefix="/user")


def require_self(
    user_id: str, authenticated_id: str = Depends(get_authenticated_user)
) -> None:
    if authenticated_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to view this resource",
        )


@router.post(
    "/register",
    response_model=UserRegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_user_(
    res: Response,
    req: UserRegisterRequest,
    user_container: ContainerProxy = Depends(get_user_container),
):
    hashed, salt = hash_password(req.password)
    refresh_token = create_refresh_token()

    user_model = UserModel.from_register_req(
        req=req, salt=salt, hashed=hashed, refresh_token=refresh_token
    )

    try:
        user_id = await create_user(user_model, user_container)
        access_token = create_jwt_access_token(user_id=user_id)
        res.set_cookie(
            key="access_token", value=f"Bearer {access_token}", httponly=True
        )  # TODO: Secure in prod
        res.set_cookie(
            key="refresh_token", value=refresh_token, httponly=True
        )  # TODO: Secure in prod
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating user: {e}",
        )
    return UserRegisterResponse(**user_model.model_dump())


@router.post("/login", status_code=status.HTTP_204_NO_CONTENT)
async def login_user_(
    req: UserLoginRequest,
    res: Response,
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        user = await get_user(user_id=req.email, container=user_container)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting user: {e}",
        )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    if not verify_password(req.password, user.salt, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    access_token = create_jwt_access_token(user_id=req.email)
    res.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    res.set_cookie(
        key="refresh_token", value=user.refresh_token, httponly=True
    )  # TODO: Secure in prod
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout_user_(res: Response):
    res.delete_cookie(key="access_token")
    res.delete_cookie(key="refresh_token")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_(
    user_id: str,
    _: None = Depends(require_self),
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        user = await get_user(user_id=user_id, container=user_container)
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


@router.post("/{user_id}/change_password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password_(
    req: UserChangePasswordRequest,
    user_id: str,
    _: None = Depends(require_self),
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        changed = await change_password(
            user_id=user_id,
            old_password=req.old_password,
            new_password=req.new_password,
            container=user_container,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error changing password: {e}",
        )

    if not changed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Old password is incorrect",
        )


@router.patch("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def patch_user_(
    user_id: str,
    req: UserPatchRequest,
    _: None = Depends(require_self),
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        user = await get_user(user_id=user_id, container=user_container)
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
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error patching user: {e}",
        )
    if not updated:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_(
    user_id: str,
    _: None = Depends(require_self),
    user_container: ContainerProxy = Depends(get_user_container),
):
    try:
        deleted = await delete_user(user_id=user_id, container=user_container)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting user: {e}",
        )
    if not deleted:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
