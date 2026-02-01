from datetime import datetime, timezone
from uuid import uuid4
from typing import List, Optional, Any
from src.models.misc import MonthYear
from jsonpatch import JsonPatch  # type: ignore
from pydantic import BaseModel, EmailStr, Field


# Misc models for resumes
class PersonalDetails(BaseModel):
    job_title: Optional[str] = None
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None
    nationality: Optional[str] = None


class Employment(BaseModel):
    order: Optional[int] = None
    degree: Optional[str] = None
    institution: Optional[str] = None
    start_date: Optional[MonthYear] = None
    end_date: Optional[MonthYear] = None
    location: Optional[str] = None
    description: Optional[str] = None


class Skill(BaseModel):
    order: Optional[int] = None
    name: Optional[str] = None
    proficiency: Optional[str] = None


class Summary(BaseModel):
    content: Optional[str] = None


#############################################
# ============= RESPONSE MODEL =============#
#############################################


# Response model for GET/
class ResumeListResponse(BaseModel):
    id: str = Field(description="Resume UUID")
    title: str = Field(description="Resume title")
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)


# Response model for GET/{resume_id}
class ResumeResponse(BaseModel):
    id: str = Field(description="Resume UUID")
    user_id: EmailStr = Field(description="User email (pkey)")
    title: str = Field(description="Resume title", default="Untitled Resume")
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    personal_details: Optional[PersonalDetails] = None
    employments: Optional[List[Employment]] = None
    skills: Optional[List[Skill]] = None
    summaries: Optional[List[Summary]] = None


# Response model for POST/
class ResumeCreateResponse(BaseModel):
    id: str = Field(description="Resume UUID")
    title: str = Field(description="Resume title")
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)


#############################################
# ============= REQUEST MODEL ==============#
#############################################


# Request model for POST/
class ResumeCreateRequest(BaseModel):
    title: str = Field(description="Resume title", default="Untitled Resume")


# Request model for PATCH/{resume_id}
class ResumePatchRequest(BaseModel):
    title: str = Field(description="Resume title")
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    personal_details: Optional[PersonalDetails] = None
    employments: Optional[List[Employment]] = None
    skills: Optional[List[Skill]] = None
    summaries: Optional[List[Summary]] = None


#############################################
# ============== RESUME MODEL ==============#
#############################################


class ResumeModel(BaseModel):
    id: str = Field(description="Resume UUID")
    user_id: EmailStr = Field(description="User email (pkey)")
    title: str = Field(description="Resume title")
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    personal_details: Optional[PersonalDetails] = None
    employments: Optional[List[Employment]] = None
    skills: Optional[List[Skill]] = None
    summaries: Optional[List[Summary]] = None

    @classmethod
    def from_create_req(
        cls, req: ResumeCreateRequest, user_id: EmailStr
    ) -> "ResumeModel":
        now = datetime.now(timezone.utc).timestamp()
        return cls(
            id=str(uuid4()),
            user_id=user_id,
            title=req.title,
            created_at=now,
            updated_at=now,
        )

    def generate_patch_diff(
        self, patch_req: ResumePatchRequest
    ) -> list[dict[str, Any]]:
        # Create a dict of original object and updated object
        ori_obj = self.model_dump()

        new_obj = ori_obj.copy()
        patch_dict = patch_req.model_dump(exclude_unset=True, exclude_none=True)
        new_obj.update(patch_dict)

        # Generate JSON Patch diff
        patch = JsonPatch.from_diff(ori_obj, new_obj)  # type: ignore
        return list(patch)
