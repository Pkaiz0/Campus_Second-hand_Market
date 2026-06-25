"""商品模块 API 路由"""

from typing import Optional

from fastapi import APIRouter, Depends, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductStatusUpdate,
    ProductResponse,
    ProductDetailResponse,
)
from app.schemas.common import ResponseModel, PaginatedData, PaginatedResponse
from app.services.product import (
    create_product,
    update_product,
    upload_product_images,
    change_product_status,
    delete_product,
    get_product_detail,
    get_products,
)
from app.utils.deps import get_current_user, get_current_user_optional
from app.models.user import User

router = APIRouter()


@router.get("", response_model=PaginatedResponse[ProductResponse])
async def list_products(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词（标题）"),
    category: Optional[str] = Query(None, description="商品分类"),
    condition: Optional[str] = Query(None, description="新旧程度"),
    min_price: Optional[float] = Query(None, ge=0, description="最低价格"),
    max_price: Optional[float] = Query(None, ge=0, description="最高价格"),
    seller_id: Optional[int] = Query(None, description="卖家 ID"),
    status: Optional[str] = Query(None, description="商品状态: 在售/已售出/下架"),
    include_delisted: bool = Query(False, description="是否包含下架商品"),
    current_user: User | None = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    """商品列表（公开，登录用户可看到自己的收藏/点赞状态）"""
    result = await get_products(
        db=db,
        page=page,
        page_size=page_size,
        keyword=keyword,
        category=category,
        condition=condition,
        min_price=min_price,
        max_price=max_price,
        seller_id=seller_id,
        status=status,
        include_delisted=include_delisted,
        current_user_id=current_user.id if current_user else None,
    )
    return PaginatedResponse(data=result)


@router.get("/me", response_model=PaginatedResponse[ProductResponse])
async def list_my_products(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="商品状态: 在售/已售出/下架"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前登录用户的商品（包含下架商品）"""
    result = await get_products(
        db=db,
        page=page,
        page_size=page_size,
        seller_id=current_user.id,
        status=status,
        include_delisted=True,
        current_user_id=current_user.id,
    )
    return PaginatedResponse(data=result)


@router.get("/{product_id}", response_model=ResponseModel[ProductDetailResponse])
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
):
    """商品详情（公开）"""
    result = await get_product_detail(db, product_id)
    return ResponseModel(data=result)


@router.post("", response_model=ResponseModel[ProductResponse], status_code=201)
async def create(
    data: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """发布商品（需登录）"""
    result = await create_product(db, data, current_user)
    return ResponseModel(code=201, message="商品发布成功", data=result)


@router.put("/{product_id}", response_model=ResponseModel[ProductResponse])
async def update(
    product_id: int,
    data: ProductUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """编辑商品（需登录，仅卖家）"""
    result = await update_product(db, product_id, data, current_user)
    return ResponseModel(data=result)


@router.delete("/{product_id}", response_model=ResponseModel)
async def delete(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除商品（需登录，仅卖家）"""
    await delete_product(db, product_id, current_user)
    return ResponseModel(message="商品已删除")


@router.post("/{product_id}/images", response_model=ResponseModel[ProductResponse])
async def upload_image(
    product_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """上传商品图片（需登录，仅卖家，最多 6 张）"""
    result = await upload_product_images(db, product_id, file, current_user)
    return ResponseModel(data=result)


@router.patch("/{product_id}/status", response_model=ResponseModel[ProductResponse])
async def update_status(
    product_id: int,
    data: ProductStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """变更商品状态（需登录，仅卖家）"""
    result = await change_product_status(db, product_id, data, current_user)
    return ResponseModel(data=result)
