# Phase 1: 项目骨架搭建 — 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 搭建前后端项目骨架：FastAPI 后端可运行、MySQL 数据库连接就绪、7 张表模型定义完成、JWT 认证基础设施就位、Vue3+Element Plus 前端可运行、登录/注册前后端打通。

**Architecture:** 经典前后端分离：FastAPI 后端（app/ 目录按 models/schemas/routers/services/utils 分层）监听 8000 端口，Vue3+Vite 前端监听 5173 端口，Vite 开发代理将 `/api` 和 `/ws` 转发到后端。

**Tech Stack:** FastAPI + SQLAlchemy 2.0 async + MySQL + Alembic + python-jose(JWT) + passlib(bcrypt) | Vue3 + Vite + Element Plus + Axios + Vue Router + Pinia

---

## 文件清单

### 后端（Backend）
| 文件 | 职责 |
|------|------|
| `backend/requirements.txt` | Python 依赖声明 |
| `backend/.env.example` | 环境变量模板 |
| `backend/app/__init__.py` | 包标记 |
| `backend/app/config.py` | 环境配置加载（DB/OSS/JWT） |
| `backend/app/database.py` | SQLAlchemy 异步引擎 + 会话工厂 |
| `backend/app/main.py` | FastAPI 入口：CORS、路由注册、app 启动 |
| `backend/app/models/__init__.py` | 导入全部模型，导出 Base |
| `backend/app/models/user.py` | User 模型 |
| `backend/app/models/product.py` | Product 模型 |
| `backend/app/models/comment.py` | Comment 模型 |
| `backend/app/models/favorite.py` | Favorite 模型 |
| `backend/app/models/like.py` | Like 模型 |
| `backend/app/models/conversation.py` | Conversation 模型 |
| `backend/app/models/message.py` | Message 模型 |
| `backend/app/schemas/__init__.py` | 包标记 |
| `backend/app/schemas/common.py` | 统一响应模型 + 分页模型 |
| `backend/app/schemas/user.py` | 用户注册/登录/响应 Schema |
| `backend/app/utils/__init__.py` | 包标记 |
| `backend/app/utils/security.py` | 密码哈希 + JWT 生成/验证 |
| `backend/app/utils/deps.py` | FastAPI 依赖：获取当前用户 |
| `backend/app/routers/__init__.py` | 路由汇总 router |
| `backend/app/routers/users.py` | 注册 + 登录 API |
| `backend/app/services/__init__.py` | 包标记 |
| `backend/app/services/auth.py` | JWT 业务逻辑 |
| `backend/app/websocket/__init__.py` | 包标记 |

### 前端（Frontend）
| 文件 | 职责 |
|------|------|
| `frontend/` | Vite + Vue3 项目（通过 npm create vue 初始化） |
| `frontend/index.html` | HTML 入口 |
| `frontend/package.json` | 依赖声明 |
| `frontend/vite.config.ts` | Vite 配置 + API 代理 |
| `frontend/src/main.js` | Vue 应用入口：注册 Element Plus / Router / Pinia |
| `frontend/src/App.vue` | 根组件：`<router-view/>` |
| `frontend/src/router/index.js` | 路由配置（Phase 1 仅 /、/login、/register） |
| `frontend/src/api/index.js` | Axios 实例 + 请求/响应拦截器 |
| `frontend/src/api/user.js` | 用户 API 封装 |
| `frontend/src/stores/auth.js` | Pinia 认证状态管理 |
| `frontend/src/composables/useAuth.js` | 认证 composable（登录/注册/登出快捷方法） |
| `frontend/src/components/NavBar.vue` | 顶部导航栏 |
| `frontend/src/views/Home.vue` | 首页占位 |
| `frontend/src/views/Login.vue` | 登录页 |
| `frontend/src/views/Register.vue` | 注册页 |

---

## Phase 1 目标验证标准

完成所有 Task 后，应可验证：

1. **后端**：`uvicorn app.main:app --reload` 启动成功，`http://localhost:8000/docs` 可看到 Swagger 文档
2. **数据库**：`alembic upgrade head` 创建全部 7 张表
3. **注册**：`POST /api/users/register` 返回成功，数据库 users 表新增记录
4. **登录**：`POST /api/users/login` 返回 JWT token
5. **前端**：`npm run dev` 启动成功，`http://localhost:5173` 可看到首页
6. **前后端联通**：前端登录页可成功调用后端登录接口并存储 token

---

### Task 1: 创建后端项目目录和依赖文件

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/.env.example`
- Create: `backend/app/__init__.py`

- [ ] **Step 1: 创建 requirements.txt**

```txt
fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy[asyncio]==2.0.35
aiomysql==0.2.0
alembic==1.13.2
pydantic[email]==2.9.2
pydantic-settings==2.5.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.12
oss2==2.19.0
python-dotenv==1.0.1
```

- [ ] **Step 2: 创建 .env.example**

```env
# Database
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/campus_market

# JWT
JWT_SECRET_KEY=change-me-to-a-random-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440

# Aliyun OSS (Phase 3 用到，先占位)
OSS_ACCESS_KEY_ID=your-access-key-id
OSS_ACCESS_KEY_SECRET=your-access-key-secret
OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com
OSS_BUCKET_NAME=campus-market
```

- [ ] **Step 3: 创建 app/__init__.py（空文件）**

- [ ] **Step 4: 进入 backend 目录安装依赖**

```bash
cd backend && pip install -r requirements.txt
```

- [ ] **Step 5: Commit**

```bash
git add backend/requirements.txt backend/.env.example backend/app/__init__.py
git commit -m "feat: add backend dependency files and env template"
```

---

### Task 2: 后端配置模块

**Files:**
- Create: `backend/app/config.py`

- [ ] **Step 1: 创建 config.py**

```python
"""应用配置 —— 从环境变量加载"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 数据库
    database_url: str = "mysql+aiomysql://root:password@localhost:3306/campus_market"

    # JWT
    jwt_secret_key: str = "change-me-to-a-random-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440  # 24 小时

    # 阿里云 OSS
    oss_access_key_id: str = ""
    oss_access_key_secret: str = ""
    oss_endpoint: str = "oss-cn-hangzhou.aliyuncs.com"
    oss_bucket_name: str = "campus-market"

    # 上传限制
    max_upload_size_mb: int = 5
    allowed_image_types: list[str] = ["image/jpeg", "image/png", "image/webp"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
```

- [ ] **Step 2: 测试——用 Python 验证配置可加载**

```bash
cd backend && python -c "from app.config import settings; print(settings.database_url)"
```
Expected: 打印数据库连接串

- [ ] **Step 3: Commit**

```bash
git add backend/app/config.py
git commit -m "feat: add application config from env"
```

---

### Task 3: 数据库连接模块

**Files:**
- Create: `backend/app/database.py`

- [ ] **Step 1: 创建 database.py**

```python
"""SQLAlchemy 异步引擎与会话工厂"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = create_async_engine(settings.database_url, echo=False, pool_size=10, max_overflow=20)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    """所有 ORM 模型的基类"""
    pass


async def get_db() -> AsyncSession:
    """FastAPI 依赖注入 —— 获取数据库会话"""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/database.py
git commit -m "feat: add async database engine and session"
```

---

### Task 4: 全部 7 个 ORM 模型

**Files:**
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/user.py`
- Create: `backend/app/models/product.py`
- Create: `backend/app/models/comment.py`
- Create: `backend/app/models/favorite.py`
- Create: `backend/app/models/like.py`
- Create: `backend/app/models/conversation.py`
- Create: `backend/app/models/message.py`

- [ ] **Step 1: 创建 models/user.py**

```python
"""用户模型"""

from datetime import datetime

from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    nickname: Mapped[str | None] = mapped_column(String(50), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    bio: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # 关联
    products = relationship("Product", back_populates="seller", lazy="dynamic")
    comments = relationship("Comment", back_populates="user", lazy="dynamic")
    favorites = relationship("Favorite", back_populates="user", lazy="dynamic")
    likes = relationship("Like", back_populates="user", lazy="dynamic")
```

- [ ] **Step 2: 创建 models/product.py**

```python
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
```

- [ ] **Step 3: 创建 models/comment.py**

```python
"""评论模型"""

from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="comments")
    product = relationship("Product", back_populates="comments")
```

- [ ] **Step 4: 创建 models/favorite.py**

```python
"""收藏模型"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Favorite(Base):
    __tablename__ = "favorites"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="favorites")
    product = relationship("Product", back_populates="favorites")

    __table_args__ = (
        UniqueConstraint("user_id", "product_id", name="uq_user_product_favorite"),
    )
```

- [ ] **Step 5: 创建 models/like.py**

```python
"""点赞模型"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Like(Base):
    __tablename__ = "likes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="likes")
    product = relationship("Product", back_populates="likes")

    __table_args__ = (
        UniqueConstraint("user_id", "product_id", name="uq_user_product_like"),
    )
```

- [ ] **Step 6: 创建 models/conversation.py**

```python
"""会话模型"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    seller_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    messages = relationship("Message", back_populates="conversation", lazy="dynamic", cascade="all, delete-orphan")
```

- [ ] **Step 7: 创建 models/message.py**

```python
"""消息模型"""

from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"), nullable=False, index=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    conversation = relationship("Conversation", back_populates="messages")
```

- [ ] **Step 8: 创建 models/__init__.py**

```python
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
```

- [ ] **Step 9: 验证模型可导入**

```bash
cd backend && python -c "from app.models import User, Product, Comment, Favorite, Like, Conversation, Message; print('All models OK')"
```
Expected: `All models OK`

- [ ] **Step 10: Commit**

```bash
git add backend/app/models/
git commit -m "feat: add all 7 ORM models with relationships"
```

---

### Task 5: Alembic 数据库迁移配置

**Files:**
- Create: `backend/alembic.ini`
- Create: `backend/alembic/env.py`（修改版本）
- Create: `backend/alembic/script.py.mako`

- [ ] **Step 1: 初始化 Alembic**

```bash
cd backend && alembic init alembic
```

- [ ] **Step 2: 修改 alembic/env.py**

```python
"""Alembic 迁移环境 —— 异步引擎"""

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

from app.config import settings
from app.models import Base  # 导入全部模型

config = context.config
config.set_main_option("sqlalchemy.url", settings.database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 3: 修改 alembic.ini 第 58 行（不设硬编码 URL，改由 env.py 读取）**

```ini
sqlalchemy.url = driver://user:pass@localhost/dbname
```
改为：
```ini
sqlalchemy.url =
```

- [ ] **Step 4: 生成初始迁移脚本**

```bash
cd backend && alembic revision --autogenerate -m "init: all 7 tables"
```

- [ ] **Step 5: 创建数据库 `campus_market`（如果尚未存在）**

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS campus_market DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

- [ ] **Step 6: 执行迁移创建表**

```bash
cd backend && alembic upgrade head
```

- [ ] **Step 7: 验证所有表已创建**

```bash
mysql -u root -p -e "USE campus_market; SHOW TABLES;"
```
Expected: 输出 `users`, `products`, `comments`, `favorites`, `likes`, `conversations`, `messages`, `alembic_version`

- [ ] **Step 8: Commit**

```bash
git add backend/alembic.ini backend/alembic/ backend/alembic/env.py
git commit -m "feat: configure alembic with async engine and initial migration"
```

---

### Task 6: 安全工具模块（密码 + JWT）

**Files:**
- Create: `backend/app/utils/__init__.py`
- Create: `backend/app/utils/security.py`

- [ ] **Step 1: 创建 utils/__init__.py（空文件）**

- [ ] **Step 2: 创建 utils/security.py**

```python
"""密码哈希与 JWT 令牌工具"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """对明文密码进行 bcrypt 哈希"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证明文密码与哈希是否匹配"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """生成 JWT 访问令牌"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict | None:
    """解码并验证 JWT，成功返回 payload，失败返回 None"""
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError:
        return None
```

- [ ] **Step 3: 验证密码哈希可用**

```bash
cd backend && python -c "
from app.utils.security import hash_password, verify_password
h = hash_password('test123')
assert verify_password('test123', h)
assert not verify_password('wrong', h)
print('Password hashing OK')
"
```

- [ ] **Step 4: 验证 JWT 可用**

```bash
cd backend && python -c "
from app.utils.security import create_access_token, decode_access_token
token = create_access_token({'sub': '1'})
payload = decode_access_token(token)
assert payload['sub'] == '1'
print('JWT OK')
"
```

- [ ] **Step 5: Commit**

```bash
git add backend/app/utils/
git commit -m "feat: add password hashing and JWT utilities"
```

---

### Task 7: FastAPI 认证依赖项 + 统一响应模型

**Files:**
- Create: `backend/app/utils/deps.py`
- Create: `backend/app/schemas/__init__.py`
- Create: `backend/app/schemas/common.py`

- [ ] **Step 1: 创建 utils/deps.py**

```python
"""FastAPI 依赖注入 —— 获取当前用户"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.utils.security import decode_access_token

security_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """从 JWT Bearer token 解析当前用户，token 无效或用户不存在则 401"""
    token = credentials.credentials
    payload = decode_access_token(token)
    if payload is None or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的认证令牌")

    user_id = int(payload["sub"])
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")

    return user
```

- [ ] **Step 2: 创建 schemas/common.py**

```python
"""统一响应模型"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """统一 API 响应格式"""
    code: int = 200
    message: str = "success"
    data: T | None = None


class PaginatedData(BaseModel, Generic[T]):
    """分页数据"""
    items: list[T]
    total: int
    page: int
    page_size: int


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应"""
    code: int = 200
    message: str = "success"
    data: PaginatedData[T]
```

- [ ] **Step 3: 创建 schemas/__init__.py（空文件）**

- [ ] **Step 4: Commit**

```bash
git add backend/app/utils/deps.py backend/app/schemas/
git commit -m "feat: add auth dependency and unified response schemas"
```

---

### Task 8: 用户 Pydantic Schema + 认证 Service

**Files:**
- Create: `backend/app/schemas/user.py`
- Create: `backend/app/services/__init__.py`
- Create: `backend/app/services/auth.py`

- [ ] **Step 1: 创建 schemas/user.py**

```python
"""用户相关 Pydantic Schema"""

from datetime import datetime

from pydantic import BaseModel, Field


class UserRegister(BaseModel):
    """注册请求"""
    username: str = Field(min_length=3, max_length=50, description="用户名")
    password: str = Field(min_length=6, max_length=100, description="密码")


class UserLogin(BaseModel):
    """登录请求"""
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=100)


class UserResponse(BaseModel):
    """用户信息响应（公开字段）"""
    id: int
    username: str
    nickname: str | None = None
    avatar_url: str | None = None
    bio: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """登录成功返回的 token"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
```

- [ ] **Step 2: 创建 services/__init__.py（空文件）**

- [ ] **Step 3: 创建 services/auth.py**

```python
"""认证业务逻辑"""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserRegister, UserLogin, TokenResponse, UserResponse
from app.utils.security import hash_password, verify_password, create_access_token


async def register_user(db: AsyncSession, data: UserRegister) -> TokenResponse:
    """注册新用户并直接返回 token（注册即登录）"""
    # 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == data.username))
    if result.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="用户名已被注册")

    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        nickname=data.username,  # 默认昵称 = 用户名
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )


async def login_user(db: AsyncSession, data: UserLogin) -> TokenResponse:
    """用户登录，验证帐密并返回 token"""
    result = await db.execute(select(User).where(User.username == data.username))
    user = result.scalar_one_or_none()

    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/schemas/user.py backend/app/services/
git commit -m "feat: add user schemas and auth service"
```

---

### Task 9: 用户路由（注册 + 登录 + 获取当前用户）

**Files:**
- Create: `backend/app/routers/__init__.py`
- Create: `backend/app/routers/users.py`

- [ ] **Step 1: 创建 routers/__init__.py**

```python
"""路由聚合 —— 将所有模块路由收集到一个主 router"""

from fastapi import APIRouter

from app.routers.users import router as users_router

api_router = APIRouter(prefix="/api")
api_router.include_router(users_router, prefix="/users", tags=["用户模块"])
```

- [ ] **Step 2: 创建 routers/users.py**

```python
"""用户模块 API 路由"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import UserRegister, UserLogin, TokenResponse, UserResponse
from app.schemas.common import ResponseModel
from app.services.auth import register_user, login_user
from app.utils.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/register", response_model=ResponseModel[TokenResponse])
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    """用户注册"""
    result = await register_user(db, data)
    return ResponseModel(data=result)


@router.post("/login", response_model=ResponseModel[TokenResponse])
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    """用户登录"""
    result = await login_user(db, data)
    return ResponseModel(data=result)


@router.get("/me", response_model=ResponseModel[UserResponse])
async def get_me(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息"""
    return ResponseModel(data=UserResponse.model_validate(current_user))
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/routers/
git commit -m "feat: add user routes (register, login, me)"
```

---

### Task 10: FastAPI 主入口 —— 启动 + CORS + 注册路由

**Files:**
- Create: `backend/app/main.py`

- [ ] **Step 1: 创建 main.py**

```python
"""FastAPI 应用入口"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动/关闭时的操作"""
    # 启动时
    yield
    # 关闭时
    from app.database import engine
    await engine.dispose()


app = FastAPI(
    title="校园二手商品发布平台",
    description="校园二手商品发布平台 API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS —— 开发环境允许前端 5173 访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
app.include_router(api_router)


@app.get("/")
async def root():
    """健康检查"""
    return {"status": "ok", "message": "校园二手商品发布平台运行中"}
```

- [ ] **Step 2: 启动后端验证**

```bash
cd backend && uvicorn app.main:app --reload --port 8000
```
然后浏览器访问 `http://localhost:8000/docs`，确认 Swagger 页面可见 3 个接口（注册/登录/获取当前用户）。

- [ ] **Step 3: 测试注册接口**

用 Swagger `POST /api/users/register`：
```json
{"username": "testuser", "password": "123456"}
```
验证返回 token 和用户信息。

- [ ] **Step 4: 测试登录接口**

用 Swagger `POST /api/users/login`：
```json
{"username": "testuser", "password": "123456"}
```
验证返回 token。

- [ ] **Step 5: 测试获取当前用户接口**

用 Swagger `GET /api/users/me`，在页面右上角 Authorize 填入 token（格式：`Bearer <token>`），验证返回用户信息。

- [ ] **Step 6: Commit**

```bash
git add backend/app/main.py
git commit -m "feat: add fastapi main entry with cors and routes"
```

---

### Task 11: Vue3 + Vite 前端项目初始化

**Files:**
- Create: `frontend/`（整个 Vite 项目）
- Modify: `frontend/vite.config.ts`
- Modify: `frontend/index.html`
- Modify: `frontend/src/main.js`
- Modify: `frontend/src/App.vue`

- [ ] **Step 1: 初始化 Vue3 项目**

```bash
npm create vue@latest frontend -- --typescript false --jsx false --router true --pinia true --vitest false --playwright false --eslint false
cd frontend && npm install
```

- [ ] **Step 2: 安装 Element Plus 和 Axios**

```bash
cd frontend && npm install element-plus axios
```

- [ ] **Step 3: 修改 vite.config.ts —— 添加 API 代理和自动导入配置**

```ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
      },
    },
  },
})
```

- [ ] **Step 4: 修改 src/main.js —— 注册 Element Plus + Pinia**

```js
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'

import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(ElementPlus)

app.mount('#app')
```

- [ ] **Step 5: 简化 src/App.vue**

```vue
<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup>
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
#app {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Microsoft YaHei', sans-serif;
}
</style>
```

- [ ] **Step 6: 验证前端启动**

```bash
cd frontend && npm run dev
```
访问 `http://localhost:5173`，确认页面无报错。

- [ ] **Step 7: Commit**

```bash
git add frontend/
git commit -m "feat: init vue3 project with element-plus, axios, router, pinia"
```

---

### Task 12: Axios 封装 + 用户 API

**Files:**
- Create: `frontend/src/api/index.js`
- Create: `frontend/src/api/user.js`

- [ ] **Step 1: 创建 api/index.js —— Axios 实例 + 拦截器**

```js
import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// 请求拦截器 —— 自动附加 token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器 —— 统一错误处理
api.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.code !== 200) {
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message || '请求失败'))
    }
    return res
  },
  (error) => {
    const msg = error.response?.data?.detail || error.message || '网络错误'
    ElMessage.error(msg)
    return Promise.reject(error)
  }
)

export default api
```

- [ ] **Step 2: 创建 api/user.js**

```js
import api from './index'

/** 用户注册 */
export function registerUser(username, password) {
  return api.post('/users/register', { username, password })
}

/** 用户登录 */
export function loginUser(username, password) {
  return api.post('/users/login', { username, password })
}

/** 获取当前用户信息 */
export function getCurrentUser() {
  return api.get('/users/me')
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/api/
git commit -m "feat: add axios instance with interceptors and user api"
```

---

### Task 13: Pinia 认证 Store + useAuth Composable

**Files:**
- Modify/Create: `frontend/src/stores/auth.js`
- Create: `frontend/src/composables/useAuth.js`

- [ ] **Step 1: 创建 stores/auth.js**

```js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { loginUser, registerUser, getCurrentUser } from '@/api/user'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(null)
  const isLoggedIn = computed(() => !!token.value)

  /** 登录 */
  async function login(username, password) {
    const res = await loginUser(username, password)
    token.value = res.data.access_token
    user.value = res.data.user
    localStorage.setItem('token', token.value)
    return res.data.user
  }

  /** 注册 */
  async function register(username, password) {
    const res = await registerUser(username, password)
    token.value = res.data.access_token
    user.value = res.data.user
    localStorage.setItem('token', token.value)
    return res.data.user
  }

  /** 登出 */
  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
  }

  /** 获取当前用户信息（token 有效期内恢复登录态） */
  async function fetchUser() {
    if (!token.value) return
    try {
      const res = await getCurrentUser()
      user.value = res.data
    } catch {
      // token 已过期或无效，清空状态
      logout()
    }
  }

  return { token, user, isLoggedIn, login, register, logout, fetchUser }
})
```

- [ ] **Step 2: 创建 composables/useAuth.js**

```js
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

export function useAuth() {
  const store = useAuthStore()
  const router = useRouter()

  async function handleLogin(username, password) {
    try {
      await store.login(username, password)
      ElMessage.success('登录成功')
      router.push('/')
    } catch {
      // 错误已在拦截器中处理
    }
  }

  async function handleRegister(username, password) {
    try {
      await store.register(username, password)
      ElMessage.success('注册成功')
      router.push('/')
    } catch {
      // 错误已在拦截器中处理
    }
  }

  function handleLogout() {
    store.logout()
    ElMessage.success('已退出登录')
    router.push('/')
  }

  return { handleLogin, handleRegister, handleLogout }
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/stores/auth.js frontend/src/composables/useAuth.js
git commit -m "feat: add auth store and useAuth composable"
```

---

### Task 14: 前端路由 + NavBar + Login / Register / Home 页面

**Files:**
- Modify: `frontend/src/router/index.js`
- Create: `frontend/src/components/NavBar.vue`
- Create: `frontend/src/views/Home.vue`
- Create: `frontend/src/views/Login.vue`
- Create: `frontend/src/views/Register.vue`

- [ ] **Step 1: 修改 router/index.js**

```js
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
```

- [ ] **Step 2: 创建 components/NavBar.vue**

```vue
<template>
  <el-header class="navbar">
    <div class="navbar-inner">
      <router-link to="/" class="logo">🎓 校园二手</router-link>
      <div class="nav-right">
        <template v-if="authStore.isLoggedIn">
          <span class="welcome">你好，{{ authStore.user?.nickname || authStore.user?.username }}</span>
          <el-button type="danger" size="small" @click="handleLogout">退出</el-button>
        </template>
        <template v-else>
          <el-button size="small" @click="$router.push('/login')">登录</el-button>
          <el-button type="primary" size="small" @click="$router.push('/register')">注册</el-button>
        </template>
      </div>
    </div>
  </el-header>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth'
import { useAuth } from '@/composables/useAuth'

const authStore = useAuthStore()
const { handleLogout } = useAuth()
</script>

<style scoped>
.navbar {
  background: #fff;
  border-bottom: 1px solid #eee;
  padding: 0 20px;
  position: sticky;
  top: 0;
  z-index: 100;
}
.navbar-inner {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}
.logo {
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
  text-decoration: none;
}
.nav-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.welcome {
  color: #666;
  font-size: 14px;
}
</style>
```

- [ ] **Step 3: 创建 views/Home.vue**

```vue
<template>
  <div class="home">
    <NavBar />
    <el-main>
      <div class="container">
        <h1>欢迎来到校园二手商品发布平台</h1>
        <p>在这里，你可以发现和发布校园二手好物。</p>
      </div>
    </el-main>
  </div>
</template>

<script setup>
import NavBar from '@/components/NavBar.vue'
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: 40px auto;
  text-align: center;
}
.container h1 {
  font-size: 28px;
  margin-bottom: 12px;
}
.container p {
  color: #666;
  font-size: 16px;
}
</style>
```

- [ ] **Step 4: 创建 views/Login.vue**

```vue
<template>
  <div class="auth-page">
    <div class="auth-card">
      <h2>登录</h2>
      <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="onSubmit" :loading="loading" style="width: 100%">
            登录
          </el-button>
        </el-form-item>
      </el-form>
      <p class="tip">还没有帐号？<router-link to="/register">立即注册</router-link></p>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useAuth } from '@/composables/useAuth'

const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}
const formRef = ref(null)
const loading = ref(false)
const { handleLogin } = useAuth()

async function onSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  await handleLogin(form.username, form.password)
  loading.value = false
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}
.auth-card {
  width: 400px;
  padding: 40px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}
.auth-card h2 {
  text-align: center;
  margin-bottom: 24px;
}
.tip {
  text-align: center;
  color: #999;
  font-size: 14px;
}
</style>
```

- [ ] **Step 5: 创建 views/Register.vue**

```vue
<template>
  <div class="auth-page">
    <div class="auth-card">
      <h2>注册</h2>
      <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="3-50个字符" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="至少6个字符" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="onSubmit" :loading="loading" style="width: 100%">
            注册
          </el-button>
        </el-form-item>
      </el-form>
      <p class="tip">已有帐号？<router-link to="/login">立即登录</router-link></p>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useAuth } from '@/composables/useAuth'

const form = reactive({ username: '', password: '' })
const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度 3-50', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' },
  ],
}
const formRef = ref(null)
const loading = ref(false)
const { handleRegister } = useAuth()

async function onSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  await handleRegister(form.username, form.password)
  loading.value = false
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}
.auth-card {
  width: 400px;
  padding: 40px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}
.auth-card h2 {
  text-align: center;
  margin-bottom: 24px;
}
.tip {
  text-align: center;
  color: #999;
  font-size: 14px;
}
</style>
```

- [ ] **Step 6: 验证前端登录流程**

```bash
cd frontend && npm run dev
```
1. 打开 `http://localhost:5173`，看到首页
2. 点击「注册」，创建用户 `testuser / 123456`
3. 注册成功后跳转首页，NavBar 显示用户名
4. 点击「退出」，恢复未登录状态
5. 点击「登录」，使用 `testuser / 123456` 登录
6. 登录成功，NavBar 再次显示用户名

- [ ] **Step 7: Commit**

```bash
git add frontend/src/router/index.js frontend/src/components/NavBar.vue frontend/src/views/Home.vue frontend/src/views/Login.vue frontend/src/views/Register.vue
git commit -m "feat: add router, navbar, and home/login/register pages"
```

---

### Task 15: 前后端联调验证 + 收尾

- [ ] **Step 1: 同时启动前后端**

终端 1：
```bash
cd backend && uvicorn app.main:app --reload --port 8000
```
终端 2：
```bash
cd frontend && npm run dev
```

- [ ] **Step 2: 完整流程验证**

| # | 验证点 | 操作 | 预期结果 |
|---|--------|------|----------|
| 1 | 后端 Swagger | 访问 `http://localhost:8000/docs` | 可见 3 个用户接口 |
| 2 | 注册 | Swagger POST /api/users/register | 返回 token + user |
| 3 | 数据库 | `SELECT * FROM users;` | 有刚才注册的记录 |
| 4 | 登录 | Swagger POST /api/users/login | 返回 token + user |
| 5 | 认证接口 | 带 token GET /api/users/me | 返回用户信息 |
| 6 | 前端注册 | 访问 `http://localhost:5173/register` 注册新用户 | 跳转首页，显示欢迎 |
| 7 | 前端登录 | 退出后用新用户登录 | 跳转首页，显示欢迎 |
| 8 | Token 持久化 | 刷新浏览器 | 仍保持登录态（localStorage + store） |

- [ ] **Step 3: Commit（如有遗漏文件）**

```bash
git status
git add <any remaining files>
git commit -m "chore: finalize phase 1 scaffolding"
```

---

## Phase 1 完成标志

- [x] FastAPI 后端可运行在 `localhost:8000`
- [x] MySQL 数据库 `campus_market` 包含全部 7 张表
- [x] 注册 API 可用，密码 bcrypt 加密存储
- [x] 登录 API 可用，返回 JWT token（24h 过期）
- [x] JWT 认证中间件可保护需要登录的接口
- [x] Vue3 前端可运行在 `localhost:5173`
- [x] 前端注册/登录页可调通后端接口
- [x] 登录态通过 Pinia + localStorage 持久化
- [x] NavBar 根据登录态显示不同内容
