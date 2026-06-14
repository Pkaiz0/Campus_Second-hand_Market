"""WebSocket 连接管理器 —— 管理在线用户和消息路由"""

from typing import Dict, Set
from fastapi import WebSocket
import json


class ConnectionManager:
    """管理所有活跃的 WebSocket 连接"""

    def __init__(self):
        # user_id → set of WebSocket connections (一个用户可能多端在线)
        self.active_connections: Dict[int, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        """接受 WebSocket 连接并注册用户"""
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)

    def disconnect(self, websocket: WebSocket, user_id: int):
        """移除连接，清理空集合"""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    def is_online(self, user_id: int) -> bool:
        """检查用户是否在线"""
        return user_id in self.active_connections and len(self.active_connections[user_id]) > 0

    async def send_personal(self, data: dict, user_id: int):
        """向指定用户的所有连接发送消息"""
        if user_id in self.active_connections:
            message = json.dumps(data, ensure_ascii=False)
            for ws in self.active_connections[user_id]:
                try:
                    await ws.send_text(message)
                except Exception:
                    pass  # 连接可能已断开

    async def broadcast_to_conversation(
        self, data: dict, conv_id: int, sender_id: int, other_user_id: int
    ):
        """向会话的对方发送消息（sender 自己不需要收到）"""
        await self.send_personal(data, other_user_id)

    async def broadcast_online_status(self, user_id: int, online: bool):
        """广播用户在线状态变化（给所有在线用户，或仅给相关会话方）"""
        # 简化实现：在线状态在用户连接/断开时推送给相关方
        # 这里先做基础通知，前端在聊天页面按需获取
        pass


# 全局单例
manager = ConnectionManager()
