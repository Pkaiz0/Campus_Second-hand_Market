"""路由聚合 —— 将所有模块路由收集到一个主 router"""

from fastapi import APIRouter

from app.routers.users import router as users_router
from app.routers.products import router as products_router
from app.routers.interaction import router as interaction_router
from app.routers.chat import router as chat_router
from app.routers.ai import router as ai_router

api_router = APIRouter(prefix="/api")
api_router.include_router(users_router, prefix="/users", tags=["用户模块"])
api_router.include_router(products_router, prefix="/products", tags=["商品模块"])
api_router.include_router(interaction_router, tags=["互动模块"])
api_router.include_router(chat_router, prefix="/conversations", tags=["聊天模块"])
api_router.include_router(ai_router)
