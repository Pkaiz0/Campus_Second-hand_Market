"""聊天模块 API 路由（REST 端点）"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.chat import ConversationCreate, ConversationResponse, MessageResponse
from app.schemas.common import ResponseModel, PaginatedResponse
from app.services.chat import (
    get_or_create_conversation,
    get_conversations,
    get_messages,
    save_message,
    mark_read,
)
from app.utils.deps import get_current_user
from app.models.user import User

router = APIRouter()


# ── REST: 创建/查找会话 ──

@router.post("", response_model=ResponseModel)
async def create_conversation(
    data: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """创建或查找已有会话（买家点击「联系卖家」）"""
    result = await get_or_create_conversation(db, current_user, data.product_id)
    return ResponseModel(data=result)


# ── REST: 我的会话列表 ──

@router.get("", response_model=ResponseModel)
async def list_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户的所有会话"""
    result = await get_conversations(db, current_user)
    return ResponseModel(data=result)


# ── REST: 历史消息 ──

@router.get(
    "/{conversation_id}/messages",
    response_model=PaginatedResponse[MessageResponse],
)
async def list_messages(
    conversation_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取会话历史消息"""
    result = await get_messages(db, conversation_id, current_user, page, page_size)
    return PaginatedResponse(data=result)


# ── REST: 标记已读 ──

@router.put("/{conversation_id}/read", response_model=ResponseModel)
async def mark_conversation_read(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """标记会话中的未读消息为已读"""
    await mark_read(db, conversation_id, current_user.id)
    return ResponseModel(message="已标记为已读")
