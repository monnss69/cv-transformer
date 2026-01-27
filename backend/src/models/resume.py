from datetime import datetime, timezone
from typing import List, Optional
from models.misc import MonthYear
from pydantic import BaseModel, EmailStr, Field


# Resume sections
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


class Resume(BaseModel):
    id: str = Field(description="Resume UUID")
    user_id: EmailStr = Field(description="User email (pkey)")
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    personal_details: Optional[PersonalDetails] = None
    employments: Optional[List[Employment]] = None
    skills: Optional[List[Skill]] = None
    summaries: Optional[List[Summary]] = None
