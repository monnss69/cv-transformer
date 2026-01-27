from pydantic import BaseModel, EmailStr, Field
from datetime import datetime, timezone


# User's representation in database
class UserModel(BaseModel):
    id: str = Field(description="User's email")
    username: str
    email: EmailStr
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
