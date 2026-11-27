from fastapi import APIRouter
from backend.api.routers.auth import router as auth_router
from backend.api.routers.user import router as user_router

router = APIRouter(prefix="/api/v1")

router.include_router(auth_router, tags=["auth"])
router.include_router(user_router, tags=["user"])