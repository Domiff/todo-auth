from fastapi import APIRouter, status

from backend.auth.depends import (
    CurrentUserDep,
    UserRepositoryDep,
    UserServiceDep,
)
from backend.auth.schemas import (
    CredentialsSchema,
    UserSchema,
    UserDeleteSchema,
)

router = APIRouter(prefix="/users", tags=["Users"])


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user: CurrentUserDep, user_service: UserServiceDep, user_delete: UserDeleteSchema
) -> None:
    await user_service.delete(user=user, user_delete=user_delete)


@router.patch("/restore")
async def restore_user(
    credentials: CredentialsSchema, user_service: UserServiceDep
) -> UserSchema:
    return UserSchema.model_validate(
        await user_service.restore(credentials=credentials)
    )
