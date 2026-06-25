"""互动业务逻辑（评论、收藏、点赞）"""

from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.like import Like
from app.models.product import Product, ProductStatus
from app.models.user import User
from app.schemas.interaction import CommentResponse, FavoriteResponse, LikeResponse
from app.schemas.common import PaginatedData


# ── 辅助函数 ──

async def _get_comment_or_404(db: AsyncSession, comment_id: int) -> Comment:
    """根据 ID 获取评论（含 product.seller 关系用于权限校验），不存在则 404"""
    result = await db.execute(
        select(Comment)
        .options(selectinload(Comment.product).selectinload(Product.seller))
        .where(Comment.id == comment_id)
    )
    comment = result.scalar_one_or_none()
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在",
        )
    return comment


async def _get_product_or_404(db: AsyncSession, product_id: int) -> Product:
    """根据 ID 获取商品，不存在则 404"""
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在",
        )
    return product


# ── 评论 ──

async def create_comment(
    db: AsyncSession, user: User, product_id: int, content: str
) -> CommentResponse:
    """发表评论（仅限在售或已预定商品）"""
    product = await _get_product_or_404(db, product_id)

    # 仅限在售/已预定商品可评论
    if product.status not in (ProductStatus.ON_SALE, ProductStatus.RESERVED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该商品当前状态不允许评论",
        )

    comment = Comment(
        content=content,
        user_id=user.id,
        product_id=product_id,
    )
    db.add(comment)
    await db.flush()
    await db.refresh(comment)

    # 重新查询加载 user 关系
    result = await db.execute(
        select(Comment)
        .options(selectinload(Comment.user))
        .where(Comment.id == comment.id)
    )
    comment = result.scalar_one()
    return CommentResponse.model_validate(comment)


async def delete_comment(
    db: AsyncSession, comment_id: int, user: User
) -> None:
    """删除评论：评论作者或商品卖家可删除"""
    comment = await _get_comment_or_404(db, comment_id)

    # 权限检查：评论作者 OR 商品卖家
    if comment.user_id != user.id and comment.product.seller_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此评论",
        )

    await db.delete(comment)
    await db.flush()


async def get_comments(
    db: AsyncSession, product_id: int, page: int = 1, page_size: int = 20
) -> PaginatedData:
    """获取商品评论列表（分页，时间倒序，含用户信息）"""
    # 验证商品存在
    await _get_product_or_404(db, product_id)

    query = (
        select(Comment)
        .options(selectinload(Comment.user))
        .where(Comment.product_id == product_id)
        .order_by(Comment.created_at.desc())
    )

    # 总数
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # 分页
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    comments = result.scalars().all()

    items = [CommentResponse.model_validate(c) for c in comments]

    return PaginatedData(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


# ── 收藏 ──

async def toggle_favorite(
    db: AsyncSession, user: User, product_id: int
) -> dict:
    """Toggle 收藏：未收藏则收藏，已收藏则取消"""
    await _get_product_or_404(db, product_id)

    # 查询是否已收藏
    result = await db.execute(
        select(Favorite).where(
            Favorite.user_id == user.id,
            Favorite.product_id == product_id,
        )
    )
    favorite = result.scalar_one_or_none()

    if favorite is not None:
        # 已收藏 → 取消收藏
        await db.delete(favorite)
        await db.flush()
        return {"favorited": False}
    else:
        # 未收藏 → 添加收藏
        favorite = Favorite(user_id=user.id, product_id=product_id)
        db.add(favorite)
        await db.flush()
        return {"favorited": True}


async def get_my_favorites(
    db: AsyncSession, user: User, page: int = 1, page_size: int = 20
) -> PaginatedData:
    """获取当前用户的收藏列表（按收藏时间倒序），含完整商品数据"""
    query = (
        select(Favorite)
        .options(selectinload(Favorite.product).selectinload(Product.seller))
        .where(Favorite.user_id == user.id)
        .order_by(Favorite.created_at.desc())
    )

    # 总数
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # 分页
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    favorites = result.scalars().all()

    # 构造返回数据：每个 item 包含 favorite 基本字段 + 嵌套 product
    from app.schemas.product import ProductResponse

    items = []
    for fav in favorites:
        item = {
            "id": fav.id,
            "user_id": fav.user_id,
            "product_id": fav.product_id,
            "created_at": fav.created_at,
            "product": ProductResponse.model_validate(fav.product).model_dump(),
        }
        items.append(item)

    return PaginatedData(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


# ── 我的喜欢 ──

async def get_my_likes(
    db: AsyncSession, user: User, page: int = 1, page_size: int = 20
) -> PaginatedData:
    """获取当前用户的点赞列表（按点赞时间倒序），含完整商品数据"""
    query = (
        select(Like)
        .options(selectinload(Like.product).selectinload(Product.seller))
        .where(Like.user_id == user.id)
        .order_by(Like.created_at.desc())
    )

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    likes = result.scalars().all()

    from app.schemas.product import ProductResponse

    items = []
    for like in likes:
        item = {
            "id": like.id,
            "user_id": like.user_id,
            "product_id": like.product_id,
            "created_at": like.created_at,
            "product": ProductResponse.model_validate(like.product).model_dump(),
        }
        items.append(item)

    return PaginatedData(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


# ── 点赞 ──

async def toggle_like(
    db: AsyncSession, user: User, product_id: int
) -> dict:
    """Toggle 点赞：未赞则赞，已赞则取消。返回 liked 状态 + 最新点赞数"""
    await _get_product_or_404(db, product_id)

    # 查询是否已点赞
    result = await db.execute(
        select(Like).where(
            Like.user_id == user.id,
            Like.product_id == product_id,
        )
    )
    like = result.scalar_one_or_none()

    if like is not None:
        # 已点赞 → 取消
        await db.delete(like)
        await db.flush()
        liked = False
    else:
        # 未点赞 → 添加
        like = Like(user_id=user.id, product_id=product_id)
        db.add(like)
        await db.flush()
        liked = True

    # 统计当前点赞数
    count_result = await db.execute(
        select(func.count(Like.id)).where(Like.product_id == product_id)
    )
    like_count = count_result.scalar() or 0

    return {"liked": liked, "like_count": like_count}
