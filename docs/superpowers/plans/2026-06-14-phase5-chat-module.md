# Phase 5: 聊天模块（WebSocket 实时私聊）— 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development

**Goal:** WebSocket 实时双向文字聊天 + 会话列表 + 在线状态 + 历史消息 + 「联系卖家」入口 + 「我的消息」页面

**Architecture:** 后端新建 5 文件、修改 2 文件；前端新建 4 文件、修改 3 文件

**Tech Stack:** FastAPI + SQLAlchemy 2.0 async + Pydantic v2 + Vue 3 + Element Plus + Pinia + Axios + WebSocket

**Status:** ✅ 已完成（2026-06-14）

---

## API 设计

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/conversations` | 创建/查找会话（买家和商品） | ✓ |
| GET | `/api/conversations` | 我的会话列表（含对方信息、最后消息、未读数） | ✓ |
| GET | `/api/conversations/{id}/messages` | 历史消息（分页，时间正序） | ✓ |
| PUT | `/api/conversations/{id}/read` | 标记会话已读 | ✓ |
| WS | `/ws/chat/{conv_id}?token=xxx` | WebSocket 实时双向通信 | ✓ |

## 后端文件

```
backend/app/
├── schemas/chat.py           ← ConversationCreate, ConversationResponse, MessageResponse, OtherUserBrief
├── websocket/
│   ├── __init__.py           ← 包初始化
│   └── manager.py            ← ConnectionManager（用户连接映射、消息路由、在线状态广播）
├── services/chat.py          ← 6 个业务函数（get_or_create/get_convos/get_msgs/save_msg/mark_read）
├── routers/
│   ├── chat.py               ← 4 个 REST 端点（POST/GET convos, GET msgs, PUT read）
│   ├── websocket_chat.py     ← 1 个 WebSocket 端点（/ws/chat/{id}）
│   └── __init__.py           ← 注册 chat_router（prefix="/conversations"）
└── main.py                   ← 注册 ws_router（直接在 app 上，不经过 /api 前缀）
```

## 前端文件

```
frontend/src/
├── api/chat.ts               ← 4 个 API 函数（createConversation, getConversations, getMessages, markRead）
├── composables/useWebSocket.ts ← WebSocket 连接管理（connect/send/onMessage/disconnect）
├── stores/chat.ts            ← Pinia store（会话列表/消息/在线状态/未读数/乐观更新）
├── views/Chat.vue            ← 左右分栏聊天页面（320px 会话列表 + 聊天窗口）
├── views/ProductDetail.vue   ← 激活「联系卖家」按钮 → 创建会话 → 跳转 /chat/:id
├── views/MyCenter.vue        ← 激活「我的消息」按钮 → 跳转 /chat
└── router/index.ts            ← 新增 /chat 和 /chat/:conversationId 路由（requiresAuth）
```

## 关键设计决策

1. **WebSocket 认证:** token 通过 query string 传递（`?token=xxx`），因为浏览器 WebSocket API 不支持自定义 header
2. **在线状态:** 内存中维护（ConnectionManager 的 active_connections 字典）
3. **消息格式:** JSON `{"type": "message", "content": "..."}`
4. **未读数:** 进入会话时调用 `PUT /conversations/{id}/read` 标记已读，服务端设置 `is_read = True`
5. **乐观更新:** 发送消息后本地立即显示（sender_id 使用真实用户 ID），排列在右侧蓝色气泡
6. **会话唯一性:** 应用层 "查找或创建" 模式（买家 + 商品），防止自己与自己聊天

## 验证结果

| 测试 | 结果 |
|------|------|
| 创建会话 | ✅ conversation_id=1, created=true |
| 不能与自己聊天 | ✅ 400 |
| 会话列表（含商品标题/对方信息） | ✅ |
| 历史消息（分页） | ✅ |
| 标记已读 | ✅ is_read 持久化 |
| WebSocket 连接握手 | ✅ accepted |
| WebSocket 消息发送 + 持久化 | ✅ |
| 前端构建 | ✅ 767ms 零错误 |

## 聊天架构

```
买家浏览器                    后端                      卖家浏览器
    │                         │                          │
    │── WS /ws/chat/1?token ─>│                          │
    │                         │                          │
    │── {"type":"message", ──>│                          │
    │    "content":"你好"}     │── save_message ──> DB    │
    │                         │── {"type":"message", ───>│（实时推送对方）
    │                         │    ...}                  │
    │                         │                          │
    │<── {"type":"message", ──│── {"type":"message", ──>│
    │    "content":"在的"}     │    "content":"在的"}      │── WS send
    │                         │                          │
    │── WS close ────────────>│                          │
```

## Bug 修复记录

| 问题 | 根因 | 修复 |
|------|------|------|
| 自己消息显示在左边 | 乐观更新 `sender_id: 0` 被判定为对方 | 改为 `authStore.user?.id` |
| 消息顺序反了 | API 返回正序，store 又 `reverse()` | 移除多余 reverse |
| 未读红点不消失 | 进入会话仅清理本地，未调后端标记 | 新增 `PUT /read` 端点 + `markRead` API + db.commit() |
| 页面刷新昵称丢失 | store 重启后 `user` 初始化为 null | NavBar onMounted 调 `fetchUser()` |
