# 🎓 校园智能二手商品发布平台

基于 FastAPI + Vue 3 的校园二手商品发布与交易平台，支持商品图文发布、评论点赞、买家卖家 WebSocket 实时私聊、AI 智能助手。

## 技术栈

| 层 | 技术 | 说明 |
|---|------|------|
| 后端框架 | FastAPI | 异步 Python Web 框架，自动生成 Swagger 文档 |
| ORM | SQLAlchemy 2.0 | 异步会话 + 声明式模型 |
| 数据库 | MySQL 8.0 | 关系型数据库，aiomysql 驱动 |
| 认证 | JWT | python-jose 库，24 小时有效期 |
| 密码 | bcrypt | passlib 库加密存储 |
| 图片存储 | 阿里云 OSS | oss2 SDK，支持本地兜底 |
| 实时通信 | WebSocket | FastAPI 原生支持 |
| AI 大模型 | LangChain + MiMo | 通义千问/MiMo Vision，智能发布 + 对话搜索 |
| 前端框架 | Vue 3 | Composition API + `<script setup>` + TypeScript |
| 组件库 | Element Plus | 成熟稳定的 Vue 3 组件库 |
| 状态管理 | Pinia | Vue 3 官方推荐 |
| HTTP 客户端 | Axios | 请求/响应拦截器 |
| 构建工具 | Vite | 快速 HMR |

## 功能模块

```
┌──────────────────────────────────────────────────────────────┐
│                    校园二手商品交易平台                          │
├──────────┬──────────┬──────────┬──────────┬─────────────────┤
│  用户模块 │  商品模块 │  互动模块 │  聊天模块 │    AI 助手       │
├──────────┼──────────┼──────────┼──────────┼─────────────────┤
│ · 注册    │ · 发布    │ · 评论    │ · 私聊会话 │ · 智能发布助手   │
│ · 登录    │ · 编辑    │ · 点赞    │ · 实时消息 │ · 寻物小助手     │
│ · 个人信息 │ · 下架    │          │ · 历史记录 │ · 对话式搜索     │
│ · 头像    │ · 搜索    │          │ · 未读提醒 │ · 多轮对话记忆   │
│          │ · 分类筛选 │          │          │                 │
│          │ · 图片上传 │          │          │                 │
└──────────┴──────────┴──────────┴──────────┴─────────────────┘
```

### 商品状态流转

```
卖家发布 → 在售 → 已预定 → 已售出（锁定，不可编辑/评论/私聊）
                 → 下架（仅卖家可见）
```

## AI 智能助手

### 智能发布助手

上传商品图片 → AI 自动识别 → 生成标题、描述、分类、成色，一键填入表单。

- 基于 LangChain + MiMo Vision 大模型
- 支持用户输入商品名称提示，提高识别准确度
- 图片转 base64 直接发送给 AI，不依赖存储服务

### 寻物小助手

对话式商品搜索，支持自然语言找商品和日常聊天。

- AI 解析用户意图：搜索 → 提取参数查数据库；聊天 → 直接回复
- 支持多轮对话记忆（最近 6 条历史）
- 搜索结果直接在弹窗内展示，点击查看详情不丢失对话

## 项目结构

```
Campus_Second-hand_Market/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI 入口
│   │   ├── config.py               # 环境配置（数据库/OSS/JWT/AI）
│   │   ├── database.py             # SQLAlchemy 异步引擎
│   │   ├── models/                 # ORM 模型（7 张表）
│   │   │   ├── user.py
│   │   │   ├── product.py
│   │   │   ├── comment.py
│   │   │   ├── favorite.py
│   │   │   ├── like.py
│   │   │   ├── conversation.py
│   │   │   └── message.py
│   │   ├── schemas/                # Pydantic 请求/响应模型
│   │   ├── routers/                # API 路由
│   │   │   ├── users.py            # 用户模块
│   │   │   ├── products.py         # 商品模块
│   │   │   ├── chat.py             # 聊天 REST 端点
│   │   │   ├── websocket_chat.py   # WebSocket 端点
│   │   │   ├── interaction.py      # 互动模块
│   │   │   └── ai.py               # AI 助手模块
│   │   ├── services/               # 业务逻辑层
│   │   │   ├── product.py
│   │   │   ├── chat.py
│   │   │   ├── interaction.py
│   │   │   └── ai.py               # AI 服务（LangChain + MiMo）
│   │   ├── websocket/              # WebSocket 连接管理
│   │   └── utils/                  # 工具函数
│   │       ├── security.py         # JWT + bcrypt
│   │       ├── deps.py             # 依赖注入（含可选认证）
│   │       ├── oss.py              # 阿里云 OSS
│   │       └── file_service.py     # 文件上传服务
│   ├── alembic/                    # 数据库迁移
│   ├── uploads/                    # 本地文件存储
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── views/                  # 页面组件
│   │   │   ├── Home.vue            # 首页（商品列表+分类筛选）
│   │   │   ├── Login.vue           # 登录
│   │   │   ├── Register.vue        # 注册
│   │   │   ├── ProductDetail.vue   # 商品详情+评论区
│   │   │   ├── PublishProduct.vue  # 发布商品（含 AI 助手）
│   │   │   ├── ProductEdit.vue     # 编辑商品
│   │   │   ├── MyCenter.vue        # 个人中心（商品/喜欢/收藏 Tab）
│   │   │   ├── UserProfile.vue     # 他人主页
│   │   │   ├── MyProducts.vue      # 我的商品
│   │   │   └── Chat.vue            # 聊天页面
│   │   ├── components/             # 公共组件
│   │   │   ├── NavBar.vue          # 导航栏
│   │   │   ├── ProductCard.vue     # 商品卡片
│   │   │   ├── FloatingPanel.vue   # 悬浮面板（卖闲置/消息/寻物助手）
│   │   │   └── FinderChat.vue      # 寻物小助手对话组件
│   │   ├── stores/                 # Pinia 状态管理
│   │   ├── api/                    # Axios 请求封装
│   │   │   ├── user.ts
│   │   │   ├── product.ts
│   │   │   ├── interaction.ts
│   │   │   ├── chat.ts
│   │   │   └── ai.ts               # AI 接口
│   │   ├── composables/            # 组合式函数
│   │   ├── router/                 # 路由配置
│   │   └── assets/                 # 静态资源
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- MySQL 8.0

### 1. 克隆项目

```bash
git clone https://github.com/Pkaiz0/Campus_Second-hand_Market.git
cd Campus_Second-hand_Market
```

### 2. 配置数据库

创建 MySQL 数据库：

```sql
CREATE DATABASE campus_market DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. 启动后端

```bash
cd backend

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（复制 .env.example 为 .env 并修改数据库密码）
cp .env.example .env

# 运行数据库迁移
alembic upgrade head

# 启动服务（默认 8000 端口）
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

API 文档：http://localhost:8000/docs

### 4. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器（默认 5173 端口）
npm run dev
```

访问：http://localhost:5173

### 5. 配置 AI 助手（可选）

在 `backend/.env` 中配置 AI API Key：

```env
MIMO_API_KEY=你的APIKey
```

不配置 AI 助手也能正常使用，发布商品和搜索功能不受影响。

### 6. 配置 OSS（可选）

图片上传默认存储到本地 `backend/uploads/` 目录。如需使用阿里云 OSS，修改 `backend/.env`：

```env
OSS_ACCESS_KEY_ID=你的AccessKey
OSS_ACCESS_KEY_SECRET=你的AccessKeySecret
OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com
OSS_BUCKET_NAME=你的Bucket名称
```

不配置 OSS 也能正常使用，图片会自动存入本地。

## API 概览

### 用户模块
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/users/register` | 注册 |
| POST | `/api/users/login` | 登录 |
| GET | `/api/users/me` | 当前用户信息 |
| PUT | `/api/users/me` | 修改资料 |
| POST | `/api/users/me/avatar` | 上传头像 |
| GET | `/api/users/{id}` | 查看他人主页 |

### 商品模块
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/products` | 商品列表（分页+筛选，可选认证） |
| GET | `/api/products/me` | 我的商品（需登录） |
| GET | `/api/products/{id}` | 商品详情 |
| POST | `/api/products` | 发布商品 |
| PUT | `/api/products/{id}` | 编辑商品 |
| DELETE | `/api/products/{id}` | 删除商品 |
| POST | `/api/products/{id}/images` | 上传商品图片 |
| PATCH | `/api/products/{id}/status` | 变更状态 |

### 互动模块
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/products/{id}/comments` | 评论列表 |
| POST | `/api/products/{id}/comments` | 发表评论 |
| DELETE | `/api/comments/{id}` | 删除评论 |
| POST | `/api/products/{id}/favorite` | 收藏/取消 |
| GET | `/api/users/me/favorites` | 我的收藏 |
| POST | `/api/products/{id}/like` | 点赞/取消 |
| GET | `/api/users/me/likes` | 我的点赞 |

### 聊天模块
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/conversations` | 创建/查找会话 |
| GET | `/api/conversations` | 我的会话列表 |
| GET | `/api/conversations/{id}/messages` | 历史消息（自动标记已读） |
| PUT | `/api/conversations/{id}/read` | 标记已读 |
| WS | `/ws/chat/{id}?token=xxx` | WebSocket 实时通信 |

### AI 助手模块
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/ai/suggest` | 智能发布：图片 → 标题/描述/分类/成色 |
| POST | `/api/ai/search` | 寻物小助手：自然语言搜索商品 |

## 数据库设计

| 表名 | 说明 | 主要字段 |
|------|------|----------|
| `users` | 用户 | id, username, password_hash, nickname, avatar_url, bio, phone, address |
| `products` | 商品 | id, title, description, price, category, condition, images, status, seller_id |
| `comments` | 评论 | id, content, user_id, product_id |
| `favorites` | 收藏 | id, user_id, product_id（唯一约束） |
| `likes` | 点赞 | id, user_id, product_id（唯一约束） |
| `conversations` | 会话 | id, product_id, buyer_id, seller_id |
| `messages` | 消息 | id, conversation_id, sender_id, content, is_read |

## 开发阶段

| 阶段 | 内容 | 状态 |
|------|------|------|
| Phase 1 | 项目骨架搭建 | ✅ |
| Phase 2 | 用户模块 | ✅ |
| Phase 3 | 商品模块 | ✅ |
| Phase 4 | 互动模块 | ✅ |
| Phase 5 | WebSocket 聊天 | ✅ |
| Phase 6 | UI 优化（橙色主题、朋友圈风格） | ✅ |
| Phase 7 | AI 智能助手（LangChain + MiMo） | ✅ |

## License

MIT
