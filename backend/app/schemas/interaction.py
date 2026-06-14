"""互动模块 Pydantic Schema（评论、收藏、点赞）"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ── 共享 CommenterBrief（评论列表的用户信息行） ──

class CommenterBrief(BaseModel):
    """评论者简要信息（嵌入 CommentResponse）"""
    id: int
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    username: str

    model_config = {"from_attributes": True}


# ── 请求体 ──

class CommentCreate(BaseModel):
    """发表评论请求"""
    content: str = Field(min_length=1, max_length=500, description="评论内容，最多500字")


# ── 响应体 ──

class CommentResponse(BaseModel):
    """评论响应（含嵌套用户信息）"""
    id: int
    content: str
    user_id: int
    product_id: int
    user: Optional[CommenterBrief] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class FavoriteResponse(BaseModel):
    """收藏条目（用于"我的收藏"列表）"""
    id: int
    user_id: int
    product_id: int
    created_at: datetime
    # 嵌套商品完整数据，用于 ProductCard 渲染
    product: Optional[dict] = None

    model_config = {"from_attributes": True}


class LikeResponse(BaseModel):
    """点赞操作结果"""
    liked: bool
    like_count: int
