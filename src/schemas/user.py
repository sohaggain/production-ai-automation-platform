from pydantic import BaseModel, EmailStr


class UserUpdate(BaseModel):
    role: str | None = None
    is_active: bool | None = None


class UserPublic(BaseModel):
    id: str
    email: EmailStr
    role: str

    model_config = {"from_attributes": True}
