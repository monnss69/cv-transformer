from datetime import datetime, timezone
from typing import Any, Optional
from jsonpatch import JsonPatch  # type: ignore
from pydantic import BaseModel, EmailStr, Field


#############################################
# ============= RESPONSE MODEL =============#
#############################################


# Response model for POST /register
class UserRegisterResponse(BaseModel):
    id: str = Field(description="User's email")
    username: str
    email: EmailStr
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)


# Response model for GET /{user_id}
class UserResponse(BaseModel):
    id: str = Field(description="User's email")
    username: str
    email: EmailStr
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)


#############################################
# ============= REQUEST MODEL ==============#
#############################################


# Request model for POST /register
class UserRegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


# Request model for POST /change_password
class UserChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


# Request model for PATCH /{user_id}
class UserPatchRequest(BaseModel):
    username: Optional[str] = None
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)


# Request model for POST /login
class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


#############################################
# ============== USER MODEL ===============#
#############################################


# User's representation in database
class UserModel(BaseModel):
    id: str = Field(description="User's email")
    username: str
    password: str
    salt: str
    email: EmailStr
    refresh_token: str
    created_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)
    updated_at: float = Field(default_factory=datetime.now(timezone.utc).timestamp)

    @classmethod
    def from_register_req(
        cls, req: UserRegisterRequest, salt: str, hashed: str, refresh_token: str = ""
    ) -> "UserModel":
        now = datetime.now(timezone.utc).timestamp()
        return cls(
            id=req.email,
            username=req.username,
            password=hashed,
            salt=salt,
            refresh_token=refresh_token,
            email=req.email,
            created_at=now,
            updated_at=now,
        )

    def generate_patch_diff(self, patch_req: UserPatchRequest) -> list[Any]:
        # Create a dict of original object and updated object
        ori_obj = self.model_dump()

        new_obj = ori_obj.copy()
        patch_dict = patch_req.model_dump(exclude_unset=True, exclude_none=True)
        new_obj.update(patch_dict)

        # Generate JSON Patch diff
        patch = JsonPatch.from_diff(ori_obj, new_obj)  # type: ignore
        return list(patch)
