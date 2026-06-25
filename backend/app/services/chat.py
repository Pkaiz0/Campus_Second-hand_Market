"""聊天业务逻辑"""

from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.conversation import Conversation
from app.models.message import Message
from app.models.product import Product
from app.models.user import User
from app.schemas.chat import ConversationResponse, MessageResponse, OtherUserBrief
from app.schemas.common import PaginatedData


async def _get_conversation_or_404(
    db: AsyncSession, conversation_id: int, user_id: int
) -> Conversation:
    """获取会话（用户必须是参与者之一），否则 404"""
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conv = result.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")

    # 用户必须是买家或卖家
    if conv.buyer_id != user_id and conv.seller_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此会话")

    return conv


async def get_or_create_conversation(
    db: AsyncSession, buyer: User, product_id: int
) -> dict:
    """
    买家点击「联系卖家」时调用。
    如果已有该买家+该商品的会话 → 返回已有会话 ID
    如果没有 → 创建新会话 → 返回新会话 ID
    买家不能对自己发布的商品发起会话
    """
    # 获取商品
    result = await db.execute(
        select(Product).options(selectinload(Product.seller)).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="商品不存在")

    if product.seller_id == buyer.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能对自己的商品发起会话")

    # 查找已有会话
    result = await db.execute(
        select(Conversation).where(
            and_(
                Conversation.buyer_id == buyer.id,
                Conversation.product_id == product_id,
            )
        )
    )
    conv = result.scalar_one_or_none()

    if conv is not None:
        return {"conversation_id": conv.id, "created": False}

    # 创建新会话
    conv = Conversation(
        product_id=product_id,
        buyer_id=buyer.id,
        seller_id=product.seller_id,
    )
    db.add(conv)
    await db.flush()
    await db.refresh(conv)
    return {"conversation_id": conv.id, "created": True}


async def get_conversations(
    db: AsyncSession, user: User
) -> list:
    """
    获取用户的所有会话列表（作为买家或卖家）。
    包含：对方用户信息、商品标题、最后消息、未读数。
    按最后消息时间倒序。
    """
    # 查询用户参与的所有会话
    result = await db.execute(
        select(Conversation)
        .where(
            or_(
                Conversation.buyer_id == user.id,
                Conversation.seller_id == user.id,
            )
        )
        .order_by(Conversation.updated_at.desc())
    )
    conversations = result.scalars().all()

    items = []
    for conv in conversations:
        # 确定对方 user_id
        other_id = conv.seller_id if conv.buyer_id == user.id else conv.buyer_id

        # 获取对方用户信息
        user_result = await db.execute(select(User).where(User.id == other_id))
        other_user = user_result.scalar_one_or_none()

        # 获取商品标题
        prod_result = await db.execute(select(Product.title).where(Product.id == conv.product_id))
        product_title = prod_result.scalar_one_or_none()

        # 最后一条消息
        msg_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conv.id)
            .order_by(Message.created_at.desc())
            .limit(1)
        )
        last_msg = msg_result.scalar_one_or_none()

        # 未读数（对方发的、未读的消息）
        unread_result = await db.execute(
            select(func.count(Message.id)).where(
                and_(
                    Message.conversation_id == conv.id,
                    Message.sender_id != user.id,
                    Message.is_read == False,
                )
            )
        )
        unread_count = unread_result.scalar() or 0

        items.append(ConversationResponse(
            id=conv.id,
            product_id=conv.product_id,
            buyer_id=conv.buyer_id,
            seller_id=conv.seller_id,
            other_user=OtherUserBrief.model_validate(other_user) if other_user else None,
            product_title=product_title,
            last_message=last_msg.content if last_msg else None,
            last_message_time=last_msg.created_at if last_msg else None,
            unread_count=unread_count,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
        ))

    return items


async def get_messages(
    db: AsyncSession, conversation_id: int, user: User,
    page: int = 1, page_size: int = 50
) -> PaginatedData:
    """获取会话的历史消息（分页，时间正序）"""
    conv = await _get_conversation_or_404(db, conversation_id, user.id)

    query = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())  # 先倒序取最新
    )

    # 总数
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # 分页
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    messages = result.scalars().all()

    # 反转回正序（前端从旧到新显示）
    messages = list(reversed(messages))

    items = [MessageResponse.model_validate(m) for m in messages]

    # 自动标记对方发来的未读消息为已读
    await mark_read(db, conversation_id, user.id)

    return PaginatedData(items=items, total=total, page=page, page_size=page_size)


async def save_message(
    db: AsyncSession, conversation_id: int, sender_id: int, content: str
) -> MessageResponse:
    """保存消息到数据库"""
    # 验证会话存在且用户是参与者
    await _get_conversation_or_404(db, conversation_id, sender_id)

    msg = Message(
        conversation_id=conversation_id,
        sender_id=sender_id,
        content=content,
    )
    db.add(msg)
    await db.flush()
    await db.refresh(msg)

    # 更新会话的 updated_at
    result = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conv = result.scalar_one()
    await db.flush()

    # 提交事务（WebSocket 和 REST 端点都通过服务层提交）
    await db.commit()

    return MessageResponse.model_validate(msg)


async def mark_read(
    db: AsyncSession, conversation_id: int, user_id: int
) -> None:
    """将对方发来的未读消息标记为已读"""
    await _get_conversation_or_404(db, conversation_id, user_id)

    result = await db.execute(
        select(Message).where(
            and_(
                Message.conversation_id == conversation_id,
                Message.sender_id != user_id,
                Message.is_read == False,
            )
        )
    )
    unread_messages = result.scalars().all()

    for msg in unread_messages:
        msg.is_read = True

    await db.flush()
    await db.commit()
