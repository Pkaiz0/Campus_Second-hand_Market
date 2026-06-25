"""商品业务逻辑"""

from typing import Optional

from fastapi import HTTPException, status, UploadFile
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.like import Like
from app.models.product import Product, ProductCategory, ProductCondition, ProductStatus
from app.models.user import User
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductStatusUpdate,
    ProductResponse,
    ProductDetailResponse,
)
from app.schemas.common import PaginatedData
from app.utils.file_service import upload_product_image


# ── 枚举解析辅助函数 ──


def _resolve_category(value: str) -> ProductCategory:
    """将中文字符串转为对应枚举成员，无效值抛出 422"""
    try:
        return ProductCategory(value)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"无效的商品分类: {value}",
        )


def _resolve_condition(value: str) -> ProductCondition:
    """将中文字符串转为对应枚举成员，无效值抛出 422"""
    try:
        return ProductCondition(value)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"无效的商品新旧程度: {value}",
        )


def _resolve_status(value: str) -> ProductStatus:
    """将中文字符串转为对应枚举成员，无效值抛出 422"""
    try:
        return ProductStatus(value)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"无效的商品状态: {value}",
        )


# ── 权限校验辅助函数 ──


def _verify_seller(product: Product, user: User):
    """验证当前用户是否为商品卖家"""
    if product.seller_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有商品卖家可以执行此操作",
        )


def _check_not_sold(product: Product):
    """已售出的商品不允许编辑/删除"""
    if product.status == ProductStatus.SOLD:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已售出的商品不允许修改或删除",
        )


# ── 内部查询辅助函数 ──


async def _get_product_or_404(db: AsyncSession, product_id: int) -> Product:
    """根据 ID 获取商品（带 seller 关系），不存在则 404"""
    result = await db.execute(
        select(Product)
        .options(selectinload(Product.seller))
        .where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在",
        )
    return product


# ── CRUD 函数 ──


async def create_product(
    db: AsyncSession, data: ProductCreate, seller: User
) -> ProductResponse:
    """卖家发布新商品"""
    product = Product(
        title=data.title,
        description=data.description,
        price=data.price,
        category=_resolve_category(data.category),
        condition=_resolve_condition(data.condition),
        seller_id=seller.id,
    )
    db.add(product)
    await db.flush()
    await db.refresh(product)

    # 重新查询以加载 seller 关系
    result = await db.execute(
        select(Product)
        .options(selectinload(Product.seller))
        .where(Product.id == product.id)
    )
    product = result.scalar_one()
    return ProductResponse.model_validate(product)


async def update_product(
    db: AsyncSession, product_id: int, data: ProductUpdate, user: User
) -> ProductResponse:
    """卖家编辑商品信息（全部字段可选更新）"""
    product = await _get_product_or_404(db, product_id)
    _verify_seller(product, user)
    _check_not_sold(product)

    if data.title is not None:
        product.title = data.title
    if data.description is not None:
        product.description = data.description
    if data.price is not None:
        product.price = data.price
    if data.category is not None:
        product.category = _resolve_category(data.category)
    if data.condition is not None:
        product.condition = _resolve_condition(data.condition)

    await db.flush()
    await db.refresh(product)
    # seller already loaded from _get_product_or_404
    return ProductResponse.model_validate(product)


async def upload_product_images(
    db: AsyncSession, product_id: int, file: UploadFile, user: User
) -> ProductResponse:
    """卖家上传商品图片（追加到 images 数组，最多 6 张）"""
    product = await _get_product_or_404(db, product_id)
    _verify_seller(product, user)
    _check_not_sold(product)

    current_images: list = product.images or []
    if len(current_images) >= 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="每个商品最多上传 6 张图片",
        )

    image_url = await upload_product_image(file, user.id)
    if image_url is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="图片上传失败，请检查文件类型（支持 JPEG/PNG/WebP）",
        )

    product.images = current_images + [image_url]

    await db.flush()
    await db.refresh(product)
    return ProductResponse.model_validate(product)


async def change_product_status(
    db: AsyncSession, product_id: int, data: ProductStatusUpdate, user: User
) -> ProductResponse:
    """卖家变更商品状态"""
    product = await _get_product_or_404(db, product_id)
    _verify_seller(product, user)

    new_status = _resolve_status(data.status)
    product.status = new_status

    await db.flush()
    await db.refresh(product)
    return ProductResponse.model_validate(product)


async def delete_product(db: AsyncSession, product_id: int, user: User) -> None:
    """卖家删除商品（级联删除评论、收藏、点赞）"""
    product = await _get_product_or_404(db, product_id)
    _verify_seller(product, user)
    _check_not_sold(product)

    await db.delete(product)
    await db.flush()


async def get_product_detail(
    db: AsyncSession, product_id: int, current_user: Optional[User] = None
) -> ProductDetailResponse:
    """获取商品详情（下架商品仅卖家可见）"""
    product = await _get_product_or_404(db, product_id)

    # 添加互动统计
    product.comment_count = (await db.execute(
        select(func.count(Comment.id)).where(Comment.product_id == product_id)
    )).scalar() or 0

    product.favorite_count = (await db.execute(
        select(func.count(Favorite.id)).where(Favorite.product_id == product_id)
    )).scalar() or 0

    product.like_count = (await db.execute(
        select(func.count(Like.id)).where(Like.product_id == product_id)
    )).scalar() or 0

    if product.status == ProductStatus.DELISTED:
        if current_user is None or product.seller_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="商品不存在",
            )

    return ProductDetailResponse.model_validate(product)


async def get_products(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    condition: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    seller_id: Optional[int] = None,
    status: Optional[str] = None,
    include_delisted: bool = False,
    current_user_id: Optional[int] = None,
) -> PaginatedData:
    """商品列表（分页 + 多条件筛选）"""
    query = select(Product).options(selectinload(Product.seller))

    # 按状态筛选
    if status:
        query = query.where(Product.status == _resolve_status(status))
    elif not include_delisted:
        # 默认排除下架商品
        query = query.where(Product.status != ProductStatus.DELISTED)

    # 按卖家筛选
    if seller_id is not None:
        query = query.where(Product.seller_id == seller_id)

    # 关键词搜索（标题模糊匹配）
    if keyword:
        query = query.where(Product.title.ilike(f"%{keyword}%"))

    # 分类筛选
    if category:
        query = query.where(Product.category == _resolve_category(category))

    # 新旧程度筛选
    if condition:
        query = query.where(Product.condition == _resolve_condition(condition))

    # 价格区间
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)

    # 总数
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # 分页 + 排序（最新优先）
    offset = (page - 1) * page_size
    query = query.order_by(Product.created_at.desc()).offset(offset).limit(page_size)

    result = await db.execute(query)
    products = result.scalars().all()

    # 批量获取互动统计
    if products:
        product_ids = [p.id for p in products]

        # 评论数
        comment_counts = dict(
            (await db.execute(
                select(Comment.product_id, func.count(Comment.id))
                .where(Comment.product_id.in_(product_ids))
                .group_by(Comment.product_id)
            )).all()
        )

        # 收藏数
        favorite_counts = dict(
            (await db.execute(
                select(Favorite.product_id, func.count(Favorite.id))
                .where(Favorite.product_id.in_(product_ids))
                .group_by(Favorite.product_id)
            )).all()
        )

        # 点赞数
        like_counts = dict(
            (await db.execute(
                select(Like.product_id, func.count(Like.id))
                .where(Like.product_id.in_(product_ids))
                .group_by(Like.product_id)
            )).all()
        )

        # 当前用户的收藏/点赞状态
        favorited_ids = set()
        liked_ids = set()
        if current_user_id:
            fav_rows = (await db.execute(
                select(Favorite.product_id).where(
                    Favorite.user_id == current_user_id,
                    Favorite.product_id.in_(product_ids),
                )
            )).scalars().all()
            favorited_ids = set(fav_rows)

            like_rows = (await db.execute(
                select(Like.product_id).where(
                    Like.user_id == current_user_id,
                    Like.product_id.in_(product_ids),
                )
            )).scalars().all()
            liked_ids = set(like_rows)

        for p in products:
            p.comment_count = comment_counts.get(p.id, 0)
            p.favorite_count = favorite_counts.get(p.id, 0)
            p.like_count = like_counts.get(p.id, 0)
            p.is_favorited = p.id in favorited_ids
            p.is_liked = p.id in liked_ids

    items = [ProductResponse.model_validate(p) for p in products]

    return PaginatedData(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )
