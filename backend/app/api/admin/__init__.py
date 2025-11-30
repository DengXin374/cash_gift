"""Admin API routes package."""
from fastapi import APIRouter

from app.api.admin.auth import router as auth_router
from app.api.admin.roles import router as roles_router
from app.api.admin.users import router as users_router
from app.api.admin.stats import router as stats_router
from app.api.admin.config import router as config_router


admin_router = APIRouter()
admin_router.include_router(auth_router)
admin_router.include_router(roles_router)
admin_router.include_router(users_router)
admin_router.include_router(stats_router)
admin_router.include_router(config_router)
