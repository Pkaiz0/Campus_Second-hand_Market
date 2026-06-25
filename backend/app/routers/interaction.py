"""互动模块 API 路由（评论、收藏、点赞）"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.interaction import CommentCreate, CommentResponse, LikeResponse
from app.schemas.common import ResponseModel, PaginatedResponse
from app.services.interaction import (
    create_comment,
    delete_comment,
    get_comments,
    toggle_favorite,
    get_my_favorites,
    get_my_likes,
    toggle_like,
)
from app.utils.deps import get_current_user
from app.models.user import User

router = APIRouter()


# ── 评论 ──

@router.get(
    "/products/{product_id}/comments",
    response_model=PaginatedResponse[CommentResponse],
)
async def list_comments(
    product_id: int,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: AsyncSession = Depends(get_db),
):
    """获取商品评论列表（公开）"""
    result = await get_comments(db, product_id, page, page_size)
    return PaginatedResponse(data=result)


@router.post(
    "/products/{product_id}/comments",
    response_model=ResponseModel[CommentResponse],
    status_code=201,
)
async def add_comment(
    product_id: int,
    data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """发表评论（需登录）"""
    result = await create_comment(db, current_user, product_id, data.content)
    return ResponseModel(code=201, message="评论发表成功", data=result)


@router.delete("/comments/{comment_id}", response_model=ResponseModel)
async def remove_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除评论（需登录，评论作者或商品卖家）"""
    await delete_comment(db, comment_id, current_user)
    return ResponseModel(message="评论已删除")


# ── 收藏 ──

@router.post("/products/{product_id}/favorite", response_model=ResponseModel)
async def toggle_favorite_endpoint(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """切换收藏状态（需登录）"""
    result = await toggle_favorite(db, current_user, product_id)
    return ResponseModel(data=result)


@router.get("/users/me/favorites", response_model=PaginatedResponse)
async def my_favorites(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取我的收藏列表（需登录）"""
    result = await get_my_favorites(db, current_user, page, page_size)
    return PaginatedResponse(data=result)


@router.get("/users/me/likes", response_model=PaginatedResponse)
async def my_likes(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取我的点赞列表（需登录）"""
    result = await get_my_likes(db, current_user, page, page_size)
    return PaginatedResponse(data=result)


# ── 点赞 ──

@router.post(
    "/products/{product_id}/like",
    response_model=ResponseModel[LikeResponse],
)
async def toggle_like_endpoint(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """切换点赞状态（需登录）"""
    result = await toggle_like(db, current_user, product_id)
    return ResponseModel(data=result)
