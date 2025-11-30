"""API v1 routes package."""
from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.contacts import router as contacts_router
from app.api.v1.ledger import router as ledger_router
from app.api.v1.ai import router as ai_router
from app.api.v1.import_export import router as import_export_router
from app.api.v1.stats import router as stats_router
from app.api.v1.share import router as share_router


api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(contacts_router)
api_router.include_router(ledger_router)
api_router.include_router(ai_router)
api_router.include_router(import_export_router)
api_router.include_router(stats_router)
api_router.include_router(share_router)
