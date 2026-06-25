"""商品模型"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import String, Text, JSON, DateTime, Numeric, Enum as SAEnum, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

import enum


class ProductCategory(str, enum.Enum):
    DIGITAL = "数码"
    TEXTBOOK = "教材"
    CLOTHING = "服饰"
    DORM = "宿舍用品"
    SPORTS = "运动"
    BEAUTY = "美妆"
    OTHER = "其他"


class ProductCondition(str, enum.Enum):
    NEW = "全新"
    LIKE_NEW = "几乎全新"
    LIGHT_USE = "轻微使用痕迹"
    HEAVY_USE = "明显使用痕迹"


class ProductStatus(str, enum.Enum):
    ON_SALE = "在售"
    RESERVED = "已预定"
    SOLD = "已售出"
    DELISTED = "下架"


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    category: Mapped[ProductCategory] = mapped_column(
        SAEnum(ProductCategory), nullable=False
    )
    condition: Mapped[ProductCondition] = mapped_column(
        SAEnum(ProductCondition), nullable=False
    )
    images: Mapped[dict | None] = mapped_column(JSON, nullable=True, comment="OSS URL 数组，最多6张，首张为封面")
    status: Mapped[ProductStatus] = mapped_column(
        SAEnum(ProductStatus), default=ProductStatus.ON_SALE, nullable=False
    )
    seller_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # 关联
    seller = relationship("User", back_populates="products")
    comments = relationship("Comment", back_populates="product", lazy="dynamic", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="product", lazy="dynamic", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="product", lazy="dynamic", cascade="all, delete-orphan")
