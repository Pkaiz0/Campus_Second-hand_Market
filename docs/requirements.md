# 校园二手商品发布平台 — 项目需求文档

> 版本：v1.0 | 日期：2026-06-12 | 状态：已确认

---

## 一、项目概述

### 1.1 项目背景

校园二手商品发布平台，面向高校学生群体，提供闲置物品的发布、浏览、互动与交易沟通服务。项目定位为课程/毕业设计，功能完整性优先，不考虑真实上线部署与运维。

### 1.2 核心功能

- 用户注册登录（帐号密码 + JWT 认证）
- 商品图文发布（含分类、成色、多图上传至阿里云 OSS）
- 商品状态流转（在售 → 已预定 → 已售出 / 下架）
- 商品评论、收藏、点赞
- 买家卖家 WebSocket 实时文字私聊 + 在线状态
- 个人中心（信息管理、我的商品、收藏、消息）

### 1.3 技术栈

| 层 | 技术 | 版本/说明 |
|---|------|-----------|
| 后端框架 | FastAPI | 异步，自动生成 Swagger 文档 |
| ORM | SQLAlchemy | 2.0 异步会话 |
| 数据校验 | Pydantic | v2，FastAPI 原生绑定 |
| 数据库 | MySQL | 8.0 |
| 数据库迁移 | Alembic | SQLAlchemy 配套 |
| 认证 | JWT | python-jose 库 |
| 密码加密 | bcrypt | passlib 库 |
| 图片存储 | 阿里云 OSS | oss2 SDK |
| WebSocket | FastAPI 原生 | 无需额外依赖 |
| --- | --- | --- |
| 前端框架 | Vue 3 | Composition API，`<script setup>` 风格 |
| 组件库 | Element Plus | 成熟稳定 |
| HTTP 客户端 | Axios | 请求/响应拦截，统一错误处理 |
| 路由 | Vue Router | v4 |
| 状态管理 | Pinia | Vue3 官方推荐 |
| WebSocket | 原生 API | 封装为 composable |
| 构建工具 | Vite | 快速 HMR |

---

## 二、功能模块

### 2.1 功能全景

```
┌─────────────────────────────────────────────────┐
│              校园二手商品发布平台                    │
├──────────┬──────────┬──────────┬────────────────┤
│  用户模块 │  商品模块 │  互动模块 │    聊天模块      │
├──────────┼──────────┼──────────┼────────────────┤
│ · 注册    │ · 发布    │ · 评论    │ · 私聊会话       │
│ · 登录    │ · 编辑    │ · 收藏    │ · 实时消息       │
│ · 个人信息 │ · 下架    │ · 点赞    │ · 在线状态       │
│ · 头像    │ · 搜索    │          │ · 历史消息       │
│          │ · 分类筛选 │          │                │
│          │ · 图片上传 │          │                │
└──────────┴──────────┴──────────┴────────────────┘
```

### 2.2 用户模块

| 功能 | 说明 |
|------|------|
| 注册 | 用户名 + 密码注册，用户名唯一 |
| 登录 | 帐号密码登录，返回 JWT token |
| 个人信息 | 查看/修改昵称、简介、联系方式等 |
| 头像 | 上传头像至 OSS，展示在各处 |

> 不做校园身份校验，任意注册用户即可使用全部功能。

### 2.3 商品模块

#### 2.3.1 商品字段

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| 标题 | VARCHAR(100) | ✓ | 商品名称 |
| 描述 | TEXT | ✓ | 文字描述（纯文本/富文本） |
| 价格 | DECIMAL(10,2) | ✓ | 单位：元 |
| 分类 | ENUM | ✓ | 数码 / 教材 / 服饰 / 宿舍用品 / 运动 / 美妆 |
| 成色 | ENUM | ✓ | 全新 / 几乎全新 / 轻微使用痕迹 / 明显使用痕迹 |
| 图片 | JSON 数组 | ✗ | 最多 6 张，OSS URL 列表，首张为封面 |
| 状态 | ENUM | ✓ | 在售 / 已预定 / 已售出 / 下架 |

#### 2.3.2 商品状态流转

```
                      ┌──────────┐
         卖家发布 ──→  │   在售   │
                      └────┬─────┘
                           │
              ┌────────────┼────────────┐
              ↓            ↓            ↓
         ┌─────────┐  ┌─────────┐  ┌─────────┐
         │  已预定  │  │  已售出  │  │   下架   │
         └────┬────┘  └─────────┘  └─────────┘
              │            ↑            ↑
              └────────────┘            │
            卖家标记售出        卖家可随时下架
```

#### 2.3.3 状态规则

| 状态 | 可浏览 | 可评论 | 可收藏 | 可私聊 | 说明 |
|------|--------|--------|--------|--------|------|
| 在售 | ✓ | ✓ | ✓ | ✓ | 正常售卖 |
| 已预定 | ✓ | ✓ | ✓ | 提示已预订 | 有人预订 |
| 已售出 | ✓ | ✗ | ✗ | ✗ | 锁定，仅浏览 |
| 下架 | 仅卖家可见 | ✗ | ✗ | ✗ | 列表不展示 |

#### 2.3.4 卖家权限

- 随时编辑商品全部信息（标题、描述、价格、分类、成色、图片）
- 随时删除商品（级联删除关联评论、收藏、点赞）
- 随时修改商品状态

#### 2.3.5 商品列表功能

- 分页展示，默认按发布时间倒序
- 分类筛选（数码/教材/服饰/宿舍用品/运动/美妆）
- 成色筛选
- 关键词搜索（标题模糊匹配）
- 价格区间筛选

### 2.4 互动模块

#### 2.4.1 评论

| 项 | 说明 |
|---|------|
| 权限 | 登录用户可评论任何在售/已预定商品 |
| 内容 | 纯文本，最长 500 字 |
| 删除 | 评论者删自己评论；卖家可删自己商品下任意评论 |
| 展示 | 商品详情页时间倒序，带头像+用户名+时间 |

#### 2.4.2 收藏

| 项 | 说明 |
|---|------|
| 行为 | 登录用户 toggle 收藏/取消收藏 |
| 列表 | 个人中心「我的收藏」，按收藏时间倒序 |
| 展示 | 商品列表/详情标注收藏状态（实心/空心图标） |

#### 2.4.3 点赞

| 项 | 说明 |
|---|------|
| 对象 | 给商品点赞（非评论） |
| 行为 | toggle 点赞/取消 |
| 展示 | 商品卡片显示点赞数 |

> 收藏 = "我以后想买"，点赞 = "我觉得这东西不错"

### 2.5 聊天模块

#### 2.5.1 会话模型

- 一条会话绑定：**一个买家 + 一个卖家 + 一件商品**
- 同一买家对同一商品只能发起一条会话
- 会话由买家首次点击「联系卖家」时自动创建

#### 2.5.2 聊天流程

```
买家点击「联系卖家」
      │
      ▼
创建/查找已有 conversation
      │
      ▼
进入聊天窗口（WebSocket 实时双向通信）
      │
      ├── 发送文字消息（实时推送对方）
      ├── 接收对方消息（即时推送）
      └── 显示对方在线/离线状态
```

#### 2.5.3 在线状态

| 状态 | 展示 |
|------|------|
| 在线 | 绿点 + "在线" |
| 离线 | 灰点 + "离线" |
| 更新机制 | WebSocket 连接/断开时自动更新 |

#### 2.5.4 聊天入口

- **买家**：商品详情页 → 「联系卖家」按钮
- **卖家**：个人中心 → 「我的消息」→ 会话列表（按最新消息时间倒序，预览最后一条）
- **会话列表**：显示对方头像、最后一条消息预览、未读数量

---

## 三、数据库设计

### 3.1 ER 关系图

```
users                    products               comments
┌─────────────┐         ┌──────────────┐        ┌──────────────┐
│ id (PK)     │───┐     │ id (PK)      │───┐    │ id (PK)      │
│ username    │   │     │ title        │   │    │ content      │
│ password    │   │     │ description  │   │    │ user_id (FK) │
│ avatar_url  │   ├────>│ seller_id(FK)│   ├───>│ product_id   │
│ nickname    │   │     │ price        │   │    │ (FK)         │
│ created_at  │   │     │ images(JSON) │   │    │ created_at   │
└─────────────┘   │     │ category     │   │    └──────────────┘
                  │     │ condition    │   │
favorites         │     │ status       │   │    conversations
┌──────────────┐  │     │ created_at   │   │    ┌──────────────┐
│ id (PK)      │  │     │ updated_at   │   │    │ id (PK)      │
│ user_id (FK) │──┘     └──────────────┘   │    │ product_id   │
│ product_id   │                           │    │ (FK)         │
│ (FK)         │      likes                │    │ buyer_id(FK) │
│ created_at   │     ┌──────────────┐      │    │ seller_id    │
└──────────────┘     │ id (PK)      │      │    │ (FK)         │
                     │ user_id (FK) │      │    │ created_at   │
                     │ product_id   │      │    │ updated_at   │
                     │ (FK)         │      │    └──────────────┘
                     │ created_at   │      │
                     └──────────────┘      │    messages
                                           │    ┌──────────────┐
                                           │    │ id (PK)      │
                                           │    │ conv_id (FK) │
                                           │    │ sender_id    │
                                           │    │ (FK)         │
                                           │    │ content      │
                                           │    │ is_read      │
                                           │    │ created_at   │
                                           │    └──────────────┘
```

### 3.2 表清单

| 表名 | 说明 | 主要字段 |
|------|------|----------|
| `users` | 用户 | id, username, password_hash, nickname, avatar_url, created_at |
| `products` | 商品 | id, title, description, price, category, condition, images, status, seller_id, created_at, updated_at |
| `comments` | 评论 | id, content, user_id, product_id, created_at |
| `favorites` | 收藏 | id, user_id, product_id, created_at |
| `likes` | 点赞 | id, user_id, product_id, created_at |
| `conversations` | 会话 | id, product_id, buyer_id, seller_id, created_at, updated_at |
| `messages` | 消息 | id, conversation_id, sender_id, content, is_read, created_at |

共 **7 张表**。

---

## 四、API 设计

### 4.1 用户模块

| 方法 | 路径 | 说明 | JWT |
|------|------|------|-----|
| POST | `/api/users/register` | 注册 | ✗ |
| POST | `/api/users/login` | 登录，返回 JWT | ✗ |
| GET | `/api/users/me` | 获取当前用户信息 | ✓ |
| PUT | `/api/users/me` | 修改个人资料 | ✓ |
| POST | `/api/users/me/avatar` | 上传头像 | ✓ |
| GET | `/api/users/{id}` | 查看他人主页 | ✗ |

### 4.2 商品模块

| 方法 | 路径 | 说明 | JWT |
|------|------|------|-----|
| GET | `/api/products` | 商品列表（分页+筛选+搜索） | ✗ |
| GET | `/api/products/{id}` | 商品详情 | ✗ |
| POST | `/api/products` | 发布商品 | ✓ |
| PUT | `/api/products/{id}` | 编辑商品 | ✓ |
| DELETE | `/api/products/{id}` | 删除商品 | ✓ |
| POST | `/api/products/{id}/images` | 上传商品图片（OSS） | ✓ |
| PATCH | `/api/products/{id}/status` | 修改商品状态 | ✓ |

### 4.3 互动模块

| 方法 | 路径 | 说明 | JWT |
|------|------|------|-----|
| POST | `/api/products/{id}/comments` | 发表评论 | ✓ |
| DELETE | `/api/comments/{id}` | 删除评论 | ✓ |
| GET | `/api/products/{id}/comments` | 获取商品评论列表 | ✗ |
| POST | `/api/products/{id}/favorite` | 收藏/取消（toggle） | ✓ |
| GET | `/api/users/me/favorites` | 我的收藏列表 | ✓ |
| POST | `/api/products/{id}/like` | 点赞/取消（toggle） | ✓ |

### 4.4 聊天模块

| 方法 | 路径 | 说明 | JWT |
|------|------|------|-----|
| POST | `/api/conversations` | 创建/获取会话 | ✓ |
| GET | `/api/conversations` | 我的会话列表 | ✓ |
| GET | `/api/conversations/{id}/messages` | 历史消息 | ✓ |
| WS | `/ws/chat/{conv_id}?token=xxx` | WebSocket 实时聊天 | ✓ |

### 4.5 统一响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": { }
}
```

分页响应：

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [],
    "total": 100,
    "page": 1,
    "page_size": 20
  }
}
```

---

## 五、前端设计

### 5.1 路由与页面

| 路由 | 页面 | 说明 |
|------|------|------|
| `/` | 首页 | 商品瀑布流/列表，含搜索筛选 |
| `/login` | 登录页 | 帐号密码登录 |
| `/register` | 注册页 | 帐号密码注册 |
| `/product/:id` | 商品详情 | 含评论、收藏、点赞、联系卖家 |
| `/publish` | 发布商品 | 填写商品信息+上传图片 |
| `/edit-product/:id` | 编辑商品 | 修改商品全部信息 |
| `/user/:id` | 他人主页 | 查看该用户发布的在售商品 |
| `/me` | 个人中心 | 个人信息+快捷入口 |
| `/me/products` | 我的商品 | 我发布的全部商品 |
| `/me/favorites` | 我的收藏 | 收藏的商品列表 |
| `/me/messages` | 我的消息 | 会话列表 |
| `/me/messages/:id` | 聊天窗口 | WebSocket 实时聊天 |

共 **11 个页面**。

### 5.2 状态管理（Pinia）

| Store | 职责 |
|-------|------|
| `useAuthStore` | 用户登录状态、JWT token、用户信息 |
| `useChatStore` | 当前会话、消息列表、在线状态 |
| `useProductStore` | 商品列表缓存、筛选条件 |

### 5.3 公共组件

| 组件 | 说明 |
|------|------|
| `ProductCard` | 商品卡片（列表/首页复用） |
| `NavBar` | 顶部导航栏 |
| `UserAvatar` | 用户头像（各页面复用） |
| `ChatWindow` | 聊天窗口 |
| `ImageUploader` | 图片上传组件（OSS） |
| `Pagination` | 分页组件（封装 Element Plus） |

---

## 六、项目目录结构

```
Campus_Second-hand_Market/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 应用入口，注册路由、中间件
│   │   ├── config.py            # 环境配置（数据库、OSS、JWT 密钥）
│   │   ├── database.py          # SQLAlchemy 异步引擎与会话工厂
│   │   ├── models/              # SQLAlchemy ORM 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── product.py
│   │   │   ├── comment.py
│   │   │   ├── favorite.py
│   │   │   ├── like.py
│   │   │   ├── conversation.py
│   │   │   └── message.py
│   │   ├── schemas/             # Pydantic 请求/响应模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── product.py
│   │   │   ├── comment.py
│   │   │   └── chat.py
│   │   ├── routers/             # API 路由（按模块划分）
│   │   │   ├── __init__.py
│   │   │   ├── users.py
│   │   │   ├── products.py
│   │   │   ├── comments.py
│   │   │   ├── favorites.py
│   │   │   ├── likes.py
│   │   │   └── conversations.py
│   │   ├── services/            # 业务逻辑层
│   │   │   ├── __init__.py
│   │   │   ├── auth.py          # JWT 生成/验证
│   │   │   ├── user.py
│   │   │   ├── product.py
│   │   │   ├── comment.py
│   │   │   ├── favorite.py
│   │   │   ├── like.py
│   │   │   └── chat.py
│   │   ├── websocket/           # WebSocket 管理
│   │   │   ├── __init__.py
│   │   │   ├── manager.py       # 连接管理器（在线状态）
│   │   │   └── chat.py          # 聊天 WebSocket 端点
│   │   └── utils/               # 工具函数
│   │       ├── __init__.py
│   │       ├── security.py      # 密码哈希、JWT
│   │       ├── oss.py           # 阿里云 OSS 上传
│   │       └── deps.py          # FastAPI 依赖项（获取当前用户等）
│   ├── alembic/                 # 数据库迁移
│   │   ├── env.py
│   │   └── versions/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.js              # Vue 应用入口
│   │   ├── App.vue              # 根组件
│   │   ├── views/               # 页面组件
│   │   │   ├── Home.vue
│   │   │   ├── Login.vue
│   │   │   ├── Register.vue
│   │   │   ├── ProductDetail.vue
│   │   │   ├── PublishProduct.vue
│   │   │   ├── EditProduct.vue
│   │   │   ├── UserProfile.vue
│   │   │   ├── MyCenter.vue
│   │   │   ├── MyProducts.vue
│   │   │   ├── MyFavorites.vue
│   │   │   ├── MessageList.vue
│   │   │   └── ChatWindow.vue
│   │   ├── components/          # 公共组件
│   │   │   ├── NavBar.vue
│   │   │   ├── ProductCard.vue
│   │   │   ├── UserAvatar.vue
│   │   │   ├── ImageUploader.vue
│   │   │   └── Pagination.vue
│   │   ├── composables/         # 组合式函数
│   │   │   ├── useWebSocket.js
│   │   │   └── useAuth.js
│   │   ├── stores/              # Pinia 状态管理
│   │   │   ├── auth.js
│   │   │   ├── chat.js
│   │   │   └── product.js
│   │   ├── api/                 # Axios 请求封装
│   │   │   ├── index.js         # Axios 实例 + 拦截器
│   │   │   ├── user.js
│   │   │   ├── product.js
│   │   │   ├── comment.js
│   │   │   ├── favorite.js
│   │   │   ├── like.js
│   │   │   └── chat.js
│   │   ├── router/
│   │   │   └── index.js         # 路由配置
│   │   └── utils/
│   │       └── index.js         # 工具函数
│   ├── index.html
│   ├── package.json
│   └── vite.config.ts
└── docs/
    └── requirements.md          # 本文档
```

---

## 七、非功能性需求

### 7.1 安全

- 密码 bcrypt 哈希存储，不存明文
- JWT token 过期时间 24 小时
- API 除登录/注册/浏览商品外，全部需要 JWT 认证
- 商品编辑/删除校验卖家身份
- 文件上传限制：仅限图片（jpg/png/webp），单张最大 5MB

### 7.2 性能

- 商品列表分页，默认每页 20 条
- 图片使用 OSS CDN 加速
- WebSocket 连接按需建立（进入聊天窗口才连接）

### 7.3 可用性

- 统一错误响应格式
- 前端表单校验 + 后端数据校验双重保障
- 关键操作有确认弹窗（删除商品、下架等）

---

## 八、开发顺序建议

| 阶段 | 内容 | 预估工作量 |
|------|------|-----------|
| Phase 1 | 项目骨架搭建（前后端项目初始化、数据库连接、JWT 认证） | 基础 |
| Phase 2 | 用户模块（注册、登录、个人中心、头像上传） | 基础 |
| Phase 3 | 商品模块（发布、编辑、删除、列表、搜索、图片上传 OSS） | 核心 |
| Phase 4 | 互动模块（评论、收藏、点赞） | 依赖 Phase 3 |
| Phase 5 | 聊天模块（WebSocket 实时私聊、在线状态） | 较复杂 |
| Phase 6 | 完善与收尾（UI 打磨、错误处理、边界情况） | 收尾 |

---

> 本文档作为后续开发的基础，所有模块设计均已经过确认。如有变更需求，请更新本文档并同步通知。
