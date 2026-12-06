from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class CredentialsSchema(BaseModel):
    email: EmailStr
    password: str


class TgSyncCredentialsSchema(BaseModel):
    email: EmailStr
    password: str
    tg_id: int


class TokenSchema(BaseModel):
    access: str
    type: str = "bearer"


class UserSchema(BaseModel):
    id: int
    email: EmailStr
    tg_id: int | None
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserDeleteSchema(BaseModel):
    is_soft: bool
