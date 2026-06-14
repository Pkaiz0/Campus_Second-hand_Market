"""WebSocket 聊天端点（注册在 app 上，不使用 /api 前缀）"""

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.utils.security import decode_access_token
from app.websocket.manager import manager

router = APIRouter()


@router.websocket("/ws/chat/{conversation_id}")
async def websocket_chat(
    websocket: WebSocket,
    conversation_id: int,
    token: str = Query(...),
):
    """WebSocket 实时聊天端点"""
    # 1. 验证 JWT token
    payload = decode_access_token(token)
    if payload is None or "sub" not in payload:
        await websocket.close(code=4001, reason="无效的认证令牌")
        return

    user_id = int(payload["sub"])

    # 2. 获取独立数据库会话
    from app.database import async_session
    async with async_session() as db:
        try:
            from app.services.chat import _get_conversation_or_404
            conv = await _get_conversation_or_404(db, conversation_id, user_id)
            other_user_id = conv.seller_id if conv.buyer_id == user_id else conv.buyer_id
        except Exception:
            await websocket.close(code=4004, reason="会话不存在或无权访问")
            return

    # 3. 注册连接
    await manager.connect(websocket, user_id)

    # 4. 通知对方在线
    await manager.send_personal(
        {"type": "online_status", "user_id": user_id, "online": True},
        other_user_id,
    )

    try:
        while True:
            data = await websocket.receive_json()

            if data.get("type") == "message" and data.get("content", "").strip():
                content = data["content"].strip()

                # 保存消息
                async with async_session() as db:
                    from app.services.chat import save_message
                    msg = await save_message(db, conversation_id, user_id, content)

                # 推送给对方
                await manager.send_personal(
                    {
                        "type": "message",
                        "id": msg.id,
                        "conversation_id": conversation_id,
                        "sender_id": user_id,
                        "content": content,
                        "is_read": False,
                        "created_at": msg.created_at.isoformat(),
                    },
                    other_user_id,
                )

    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        manager.disconnect(websocket, user_id)
        await manager.send_personal(
            {"type": "online_status", "user_id": user_id, "online": False},
            other_user_id,
        )
