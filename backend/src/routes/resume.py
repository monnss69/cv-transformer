from fastapi import APIRouter, Depends, status, HTTPException, Response
from src.models.resume import (
    ResumeCreateRequest,
    ResumeCreateResponse,
    ResumeListResponse,
    ResumePatchRequest,
    ResumeResponse,
    ResumeModel,
)
from src.dataaccess.resume import (
    create_resume,
    delete_resume,
    get_resume,
    list_resumes,
    patch_resume,
)
from src.utils.dependencies import get_authenticated_user, get_resume_container
from azure.cosmos.aio import ContainerProxy

router = APIRouter(prefix="/resume")


@router.post(
    "", response_model=ResumeCreateResponse, status_code=status.HTTP_201_CREATED
)
async def create_resume_(
    req: ResumeCreateRequest,
    user_id: str = Depends(get_authenticated_user),
    resume_container: ContainerProxy = Depends(get_resume_container),
):
    resume_model = ResumeModel.from_create_req(req=req, user_id=user_id)
    try:
        await create_resume(resume_model, resume_container)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating resume: {e}",
        )
    return ResumeCreateResponse(
        id=resume_model.id,
        title=resume_model.title,
        created_at=resume_model.created_at,
        updated_at=resume_model.updated_at,
    )


@router.get("", response_model=list[ResumeListResponse])
async def list_resumes_(
    user_id: str = Depends(get_authenticated_user),
    resume_container: ContainerProxy = Depends(get_resume_container),
):
    try:
        resumes = await list_resumes(user_id=user_id, container=resume_container)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing resumes: {e}",
        )

    return [
        ResumeListResponse(
            id=resume.id,
            title=resume.title,
            created_at=resume.created_at,
            updated_at=resume.updated_at,
        )
        for resume in resumes
    ]


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume_(
    resume_id: str,
    user_id: str = Depends(get_authenticated_user),
    resume_container: ContainerProxy = Depends(get_resume_container),
):
    try:
        resume = await get_resume(
            resume_id=resume_id, user_id=user_id, container=resume_container
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting resume: {e}",
        )
    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )
    return ResumeResponse(**resume.model_dump())


@router.patch("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def patch_resume_(
    resume_id: str,
    req: ResumePatchRequest,
    user_id: str = Depends(get_authenticated_user),
    resume_container: ContainerProxy = Depends(get_resume_container),
):
    try:
        resume = await get_resume(
            resume_id=resume_id, user_id=user_id, container=resume_container
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting resume: {e}",
        )
    if resume is None:
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    patch_ops = resume.generate_patch_diff(req)
    try:
        updated = await patch_resume(
            resume_id=resume_id,
            user_id=user_id,
            patch_ops=patch_ops,
            container=resume_container,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error patching resume: {e}",
        )
    if not updated:
        return Response(status_code=status.HTTP_404_NOT_FOUND)


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume_(
    resume_id: str,
    user_id: str = Depends(get_authenticated_user),
    resume_container: ContainerProxy = Depends(get_resume_container),
):
    try:
        deleted = await delete_resume(
            resume_id=resume_id, user_id=user_id, container=resume_container
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting resume: {e}",
        )
    if not deleted:
        return Response(status_code=status.HTTP_404_NOT_FOUND)
