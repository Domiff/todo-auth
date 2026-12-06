from fastapi import APIRouter

from backend.auth.router.auth import router as auth_router
from backend.auth.router.users import router as users_router


router = APIRouter()
router.include_router(auth_router)
router.include_router(users_router)
