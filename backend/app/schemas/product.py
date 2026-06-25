"""商品相关 Pydantic Schema"""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, computed_field


# ── 共享 Seller 摘要（列表卡片的卖家行） ──

class SellerBrief(BaseModel):
    """卖家简要信息（嵌入 ProductResponse）"""
    id: int
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    username: str

    model_config = {"from_attributes": True}


# ── 请求体 ──

class ProductCreate(BaseModel):
    """创建商品"""
    title: str = Field(min_length=1, max_length=100, description="商品标题")
    description: str = Field(min_length=1, max_length=2000, description="商品描述")
    price: Decimal = Field(gt=0, description="价格")
    category: str = Field(description="商品分类: 数码/教材/服饰/宿舍用品/运动/美妆/其他")
    condition: str = Field(description="新旧程度: 全新/几乎全新/轻微使用痕迹/明显使用痕迹")


class ProductUpdate(BaseModel):
    """编辑商品（全部可选，只更新传入字段）"""
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, min_length=1, max_length=2000)
    price: Optional[Decimal] = Field(None, gt=0, description="价格")
    category: Optional[str] = None
    condition: Optional[str] = None


class ProductStatusUpdate(BaseModel):
    """变更商品状态"""
    status: str = Field(description="状态: 在售/已预定/已售出/下架")


# ── 响应体 ──

class ProductResponse(BaseModel):
    """商品列表响应"""
    id: int
    title: str
    description: str
    price: Decimal
    category: str
    condition: str
    images: Optional[list] = None
    status: str
    seller_id: int
    seller: Optional[SellerBrief] = None
    created_at: datetime
    updated_at: datetime

    # ── 互动统计（由 service 层子查询填充，可选） ──
    comment_count: Optional[int] = None
    favorite_count: Optional[int] = None
    like_count: Optional[int] = None
    is_favorited: Optional[bool] = None
    is_liked: Optional[bool] = None

    @computed_field
    @property
    def cover_image(self) -> Optional[str]:
        """首张图片作为封面"""
        if self.images and len(self.images) > 0:
            return self.images[0]
        return None

    model_config = {"from_attributes": True}


class ProductDetailResponse(ProductResponse):
    """商品详情响应（与列表一致）"""
    pass
