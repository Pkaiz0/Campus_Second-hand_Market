"""FastAPI 应用入口"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动/关闭时的操作"""
    yield
    # 关闭时释放数据库引擎
    from app.database import engine
    await engine.dispose()


app = FastAPI(
    title="校园二手商品发布平台",
    description="校园二手商品发布平台 API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS —— 开发环境允许前端 5173 访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles
import os

# ── WebSocket: 实时聊天（直接注册在 app 上，不走 /api 前缀）──
from app.routers.websocket_chat import router as ws_router
app.include_router(ws_router)

# 静态文件 —— 本地存储的头像等图片
uploads_dir = os.path.join(os.path.dirname(__file__), "..", "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=uploads_dir), name="static")

# 注册 API 路由
app.include_router(api_router)


@app.get("/")
async def root():
    """健康检查"""
    return {"status": "ok", "message": "校园二手商品发布平台运行中"}
