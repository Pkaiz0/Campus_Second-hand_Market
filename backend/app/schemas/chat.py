"""聊天模块 Pydantic Schema"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ── 请求体 ──

class ConversationCreate(BaseModel):
    """创建/查找会话请求（买家点击「联系卖家」时发起）"""
    product_id: int = Field(description="要咨询的商品 ID")


# ── 响应体 ──

class OtherUserBrief(BaseModel):
    """会话对方的简要信息"""
    id: int
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    username: str

    model_config = {"from_attributes": True}


class MessageResponse(BaseModel):
    """消息响应"""
    id: int
    conversation_id: int
    sender_id: int
    content: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationResponse(BaseModel):
    """会话列表项"""
    id: int
    product_id: int
    buyer_id: int
    seller_id: int
    other_user: Optional[OtherUserBrief] = None  # 对方的用户信息
    product_title: Optional[str] = None          # 商品标题
    last_message: Optional[str] = None           # 最后一条消息内容
    last_message_time: Optional[datetime] = None # 最后一条消息时间
    unread_count: int = 0                        # 未读消息数
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
