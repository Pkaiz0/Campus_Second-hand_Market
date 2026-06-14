"""导入全部模型，确保 Base.metadata 感知所有表"""

from app.database import Base
from app.models.user import User
from app.models.product import Product, ProductCategory, ProductCondition, ProductStatus
from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.like import Like
from app.models.conversation import Conversation
from app.models.message import Message

__all__ = [
    "Base",
    "User",
    "Product",
    "ProductCategory",
    "ProductCondition",
    "ProductStatus",
    "Comment",
    "Favorite",
    "Like",
    "Conversation",
    "Message",
]
