from .auth import router as auth_router
from .ecommerce import router as ecommerce_router
from .admin import router as admin_router
from .ai_design import router as ai_design_router

__all__ = ["auth_router", "ecommerce_router", "admin_router", "ai_design_router"]
