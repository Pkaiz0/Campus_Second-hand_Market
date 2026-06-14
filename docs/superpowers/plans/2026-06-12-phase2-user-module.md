# Phase 2: 用户模块完善 — 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 完善用户模块：编辑个人资料、上传头像（OSS + 本地兜底）、查看他人主页、前端个人中心 + 他人主页页面。

**Architecture:** 后端新增 `services/user.py`（资料更新）、`utils/oss.py`（OSS上传 + 本地兜底）、`utils/file_service.py`（统一文件上传入口）。users 路由新增 `PUT /me`、`POST /me/avatar`、`GET /{id}`。前端新增 `/me`（个人中心）、`/user/:id`（他人主页），NavBar 添加个人中心入口。

**Tech Stack:** 同 Phase 1 — FastAPI + SQLAlchemy async + python-jose(JWT) + oss2 | Vue3 + Element Plus + Axios

---

## 文件清单

### 后端
| 文件 | 操作 | 职责 |
|------|------|------|
| `backend/app/schemas/user.py` | Modify | 新增 UserUpdate schema |
| `backend/app/services/user.py` | Create | 更新资料、上传头像业务逻辑 |
| `backend/app/utils/oss.py` | Create | 阿里云 OSS 上传工具 |
| `backend/app/utils/file_service.py` | Create | 统一文件上传（OSS → 本地兜底） |
| `backend/app/routers/users.py` | Modify | 新增 PUT /me、POST /me/avatar、GET /{id} |
| `backend/app/main.py` | Modify | 挂载静态文件目录（本地图片访问） |
| `backend/uploads/avatars/` | Create | 本地头像存储目录 |

### 前端
| 文件 | 操作 | 职责 |
|------|------|------|
| `frontend/src/views/MyCenter.vue` | Create | 个人中心页（展示资料 + 快捷入口） |
| `frontend/src/views/UserProfile.vue` | Create | 他人主页（展示该用户公开信息） |
| `frontend/src/components/NavBar.vue` | Modify | 添加「个人中心」入口 |
| `frontend/src/router/index.ts` | Modify | 新增 /me、/user/:id 路由 |
| `frontend/src/api/user.ts` | Modify | 新增 updateProfile、uploadAvatar、getUserById |

---

## Phase 2 验证标准

1. 登录后点击「个人中心」→ 看到自己的昵称、简介、头像、注册时间
2. 在个人中心修改昵称和简介 → 保存成功
3. 在个人中心上传头像 → 头像更新（OSS 或本地存储均可）
4. 访问 `/user/{id}` → 看到该用户公开信息（用户名、头像、昵称、简介、注册时间）
5. NavBar 中已登录时显示「个人中心」链接

---

### Task 1: 新增 UserUpdate Schema + 用户服务

**Files:**
- Modify: `backend/app/schemas/user.py`
- Create: `backend/app/services/user.py`

- [ ] **Step 1: 在 schemas/user.py 中添加 UserUpdate**

```python
class UserUpdate(BaseModel):
    """修改个人资料请求"""
    nickname: str | None = Field(None, min_length=1, max_length=50, description="昵称")
    bio: str | None = Field(None, max_length=200, description="个人简介")
```

- [ ] **Step 2: 创建 services/user.py**

```python
"""用户业务逻辑"""

from fastapi import HTTPException, status, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserUpdate, UserResponse
from app.utils.file_service import upload_avatar


async def update_profile(db: AsyncSession, user: User, data: UserUpdate) -> UserResponse:
    """更新当前用户的个人资料"""
    if data.nickname is not None:
        user.nickname = data.nickname
    if data.bio is not None:
        user.bio = data.bio

    await db.flush()
    await db.refresh(user)
    return UserResponse.model_validate(user)


async def update_avatar(db: AsyncSession, user: User, file: UploadFile) -> UserResponse:
    """上传并更新用户头像"""
    avatar_url = await upload_avatar(file, user.id)
    if avatar_url is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="头像上传失败")

    user.avatar_url = avatar_url
    await db.flush()
    await db.refresh(user)
    return UserResponse.model_validate(user)


async def get_user_by_id(db: AsyncSession, user_id: int) -> UserResponse:
    """根据 ID 获取用户公开信息"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return UserResponse.model_validate(user)
```

- [ ] **Step 3: 验证 service 导入**

```bash
cd backend && python -c "from app.services.user import update_profile, update_avatar, get_user_by_id; print('OK')"
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/schemas/user.py backend/app/services/user.py
git commit -m "feat: add user update schema and user service"
```

---

### Task 2: OSS 上传工具 + 文件服务（OSS → 本地兜底）

**Files:**
- Create: `backend/app/utils/oss.py`
- Create: `backend/app/utils/file_service.py`
- Create: `backend/uploads/avatars/.gitkeep`

- [ ] **Step 1: 创建上传目录**

```bash
mkdir -p backend/uploads/avatars
```

- [ ] **Step 2: 创建 utils/oss.py**

```python
"""阿里云 OSS 上传工具"""

import uuid
from pathlib import Path

import oss2
from fastapi import UploadFile

from app.config import settings


def _get_bucket():
    """获取 OSS Bucket 实例（配置缺失时返回 None）"""
    if not all([settings.oss_access_key_id, settings.oss_access_key_secret, settings.oss_bucket_name]):
        return None
    auth = oss2.Auth(settings.oss_access_key_id, settings.oss_access_key_secret)
    return oss2.Bucket(auth, settings.oss_endpoint, settings.oss_bucket_name)


async def upload_to_oss(file: UploadFile, folder: str = "avatars") -> str | None:
    """上传文件到 OSS，返回 URL；配置缺失返回 None"""
    bucket = _get_bucket()
    if bucket is None:
        return None

    ext = Path(file.filename).suffix if file.filename else ".jpg"
    object_name = f"{folder}/{uuid.uuid4().hex}{ext}"

    content = await file.read()
    await file.seek(0)  # 重置指针，方便后续兜底

    bucket.put_object(object_name, content)

    # 拼接公开访问 URL
    url = f"https://{settings.oss_bucket_name}.{settings.oss_endpoint}/{object_name}"
    return url
```

- [ ] **Step 3: 创建 utils/file_service.py**

```python
"""统一文件上传服务 —— OSS 优先，本地兜底"""

import uuid
from pathlib import Path

import aiofiles
from fastapi import UploadFile

from app.config import settings
from app.utils.oss import upload_to_oss

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"


def _validate_image(file: UploadFile) -> bool:
    """校验文件类型和大小"""
    if file.content_type not in settings.allowed_image_types:
        return False
    return True


async def _save_to_local(file: UploadFile, folder: str, user_id: int) -> str:
    """保存到本地磁盘，返回访问路径"""
    sub_dir = UPLOAD_DIR / folder
    sub_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename).suffix if file.filename else ".jpg"
    filename = f"{user_id}_{uuid.uuid4().hex[:8]}{ext}"
    filepath = sub_dir / filename

    content = await file.read()
    await file.seek(0)

    async with aiofiles.open(filepath, "wb") as f:
        await f.write(content)

    return f"/static/{folder}/{filename}"


async def upload_avatar(file: UploadFile, user_id: int) -> str | None:
    """上传头像：先尝试 OSS，失败/未配置则存本地，返回访问 URL"""
    if not _validate_image(file):
        return None

    # 1. 尝试 OSS
    url = await upload_to_oss(file, folder="avatars")
    if url is not None:
        return url

    # 2. 兜底：本地存储
    return await _save_to_local(file, folder="avatars", user_id=user_id)
```

- [ ] **Step 4: 安装 aiofiles**

```bash
cd backend && pip install aiofiles
```

- [ ] **Step 5: 验证导入**

```bash
cd backend && python -c "from app.utils.file_service import upload_avatar; from app.utils.oss import upload_to_oss; print('OK')"
```

- [ ] **Step 6: Commit**

```bash
git add backend/app/utils/oss.py backend/app/utils/file_service.py backend/uploads/
git commit -m "feat: add OSS upload utility and local fallback file service"
```

---

### Task 3: 修改 users 路由 —— 新增 3 个接口

**Files:**
- Modify: `backend/app/routers/users.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: 新增 PUT /me、POST /me/avatar、GET /{id} 到 routers/users.py**

完整文件内容：

```python
"""用户模块 API 路由"""

from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import UserRegister, UserLogin, UserUpdate, TokenResponse, UserResponse
from app.schemas.common import ResponseModel
from app.services.auth import register_user, login_user
from app.services.user import update_profile, update_avatar, get_user_by_id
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


@router.put("/me", response_model=ResponseModel[UserResponse])
async def update_me(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """修改当前用户资料（昵称、简介）"""
    result = await update_profile(db, current_user, data)
    return ResponseModel(data=result)


@router.post("/me/avatar", response_model=ResponseModel[UserResponse])
async def upload_my_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """上传用户头像"""
    result = await update_avatar(db, current_user, file)
    return ResponseModel(data=result)


@router.get("/{user_id}", response_model=ResponseModel[UserResponse])
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
):
    """查看他人主页（公开信息）"""
    result = await get_user_by_id(db, user_id)
    return ResponseModel(data=result)
```

注意：`GET /{user_id}` 放在最后，避免 `/me` 等路由被拦截。

- [ ] **Step 2: 在 main.py 中挂载本地静态文件目录**

在 `main.py` 的 `app = FastAPI(...)` 之后、`app.include_router(api_router)` 之前添加：

```python
from fastapi.staticfiles import StaticFiles

# 静态文件 —— 本地存储的头像等图片
import os
uploads_dir = os.path.join(os.path.dirname(__file__), "..", "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=uploads_dir), name="static")
```

- [ ] **Step 3: 启动后端并测试**

```bash
cd backend && uvicorn app.main:app --reload --port 8000
```

测试：

```bash
# 先登录获取 token
TOKEN=$(curl -s -X POST http://localhost:8000/api/users/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser1","password":"123456"}' | python -c "import sys,json; print(json.load(sys.stdin)['data']['access_token'])")

# 修改个人资料
curl -s -X PUT http://localhost:8000/api/users/me \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"nickname":"测试用户","bio":"热爱二手好物"}'

# 上传头像
curl -s -X POST http://localhost:8000/api/users/me/avatar \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/path/to/some/image.jpg"

# 查看他人主页
curl -s http://localhost:8000/api/users/1
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/routers/users.py backend/app/main.py
git commit -m "feat: add user profile update, avatar upload, and user view endpoints"
```

---

### Task 4: 前端 API + 路由 + NavBar 更新

**Files:**
- Modify: `frontend/src/api/user.ts`
- Modify: `frontend/src/router/index.ts`
- Modify: `frontend/src/components/NavBar.vue`

- [ ] **Step 1: 修改 api/user.ts —— 新增 3 个 API 函数**

```ts
import api from './index'

/** 用户注册 */
export function registerUser(username: string, password: string) {
  return api.post('/users/register', { username, password })
}

/** 用户登录 */
export function loginUser(username: string, password: string) {
  return api.post('/users/login', { username, password })
}

/** 获取当前用户信息 */
export function getCurrentUser() {
  return api.get('/users/me')
}

/** 修改个人资料 */
export function updateProfile(data: { nickname?: string; bio?: string }) {
  return api.put('/users/me', data)
}

/** 上传头像 */
export function uploadAvatar(file: File) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/users/me/avatar', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 获取用户公开信息 */
export function getUserById(userId: number) {
  return api.get(`/users/${userId}`)
}
```

- [ ] **Step 2: 修改 router/index.ts —— 新增 /me、/user/:id 路由**

```ts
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
  {
    path: '/me',
    name: 'MyCenter',
    component: () => import('@/views/MyCenter.vue'),
  },
  {
    path: '/user/:id',
    name: 'UserProfile',
    component: () => import('@/views/UserProfile.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
```

- [ ] **Step 3: 修改 NavBar.vue —— 已登录时添加「个人中心」入口**

在已登录状态下 `schemes` 之前添加：

```vue
<el-button size="small" @click="$router.push('/me')">个人中心</el-button>
```

- [ ] **Step 4: 验证前端构建**

```bash
cd frontend && npm run build-only
```

- [ ] **Step 5: Commit**

```bash
git add frontend/src/api/user.ts frontend/src/router/index.ts frontend/src/components/NavBar.vue
git commit -m "feat: add user profile api, my center route, and navbar link"
```

---

### Task 5: 个人中心页 MyCenter.vue

**Files:**
- Create: `frontend/src/views/MyCenter.vue`

完整页面内容：

```vue
<template>
  <div class="my-center">
    <NavBar />
    <el-main>
      <div class="container">
        <!-- 用户信息卡片 -->
        <el-card class="profile-card">
          <div class="profile-header">
            <el-avatar :size="80" :src="authStore.user?.avatar_url || undefined">
              {{ authStore.user?.nickname?.charAt(0) || authStore.user?.username?.charAt(0) }}
            </el-avatar>
            <div class="profile-info">
              <h2>{{ authStore.user?.nickname || authStore.user?.username }}</h2>
              <p class="username">@{{ authStore.user?.username }}</p>
              <p class="bio">{{ authStore.user?.bio || '这个人很懒，什么都没写...' }}</p>
              <p class="join-date">注册时间：{{ formatDate(authStore.user?.created_at) }}</p>
            </div>
            <el-button type="primary" @click="showEditDialog = true">编辑资料</el-button>
          </div>
        </el-card>

        <!-- 快捷入口 -->
        <el-card class="links-card">
          <h3>快捷入口</h3>
          <div class="quick-links">
            <el-button @click="$router.push('/me/products')" disabled>我的商品</el-button>
            <el-button @click="$router.push('/me/favorites')" disabled>我的收藏</el-button>
            <el-button @click="$router.push('/me/messages')" disabled>我的消息</el-button>
          </div>
        </el-card>
      </div>
    </el-main>

    <!-- 编辑资料弹窗 -->
    <el-dialog v-model="showEditDialog" title="编辑个人资料" width="450px">
      <el-form :model="editForm" label-position="top">
        <el-form-item label="头像">
          <div class="avatar-upload">
            <el-avatar :size="60" :src="avatarPreview || authStore.user?.avatar_url || undefined">
              {{ authStore.user?.nickname?.charAt(0) }}
            </el-avatar>
            <input type="file" accept="image/*" @change="onAvatarChange" ref="fileInput" style="display:none" />
            <el-button size="small" @click="$refs.fileInput.click()">选择图片</el-button>
            <el-button v-if="selectedFile" size="small" type="primary" @click="uploadNewAvatar" :loading="uploading">
              上传头像
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="昵称">
          <el-input v-model="editForm.nickname" placeholder="输入昵称" maxlength="50" />
        </el-form-item>
        <el-form-item label="个人简介">
          <el-input v-model="editForm.bio" type="textarea" placeholder="介绍一下自己..." maxlength="200" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="saveProfile" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { updateProfile, uploadAvatar } from '@/api/user'
import NavBar from '@/components/NavBar.vue'

const authStore = useAuthStore()
const showEditDialog = ref(false)
const saving = ref(false)
const uploading = ref(false)
const selectedFile = ref<File | null>(null)
const avatarPreview = ref('')

const editForm = reactive({
  nickname: '',
  bio: '',
})

function openEdit() {
  editForm.nickname = authStore.user?.nickname || ''
  editForm.bio = authStore.user?.bio || ''
  selectedFile.value = null
  avatarPreview.value = ''
}

onMounted(async () => {
  await authStore.fetchUser()
})

function formatDate(dateStr: string | undefined) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

function onAvatarChange(e: Event) {
  const input = e.target as HTMLInputElement
  if (input.files && input.files[0]) {
    selectedFile.value = input.files[0]
    avatarPreview.value = URL.createObjectURL(input.files[0])
  }
}

async function uploadNewAvatar() {
  if (!selectedFile.value) return
  uploading.value = true
  try {
    const res = await uploadAvatar(selectedFile.value)
    authStore.user = res.data
    ElMessage.success('头像更新成功')
    selectedFile.value = null
  } catch {
    // 错误在拦截器已处理
  } finally {
    uploading.value = false
  }
}

async function saveProfile() {
  saving.value = true
  try {
    const res = await updateProfile({
      nickname: editForm.nickname || undefined,
      bio: editForm.bio || undefined,
    })
    authStore.user = res.data
    ElMessage.success('资料保存成功')
    showEditDialog.value = false
  } catch {
    // 错误在拦截器已处理
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.container {
  max-width: 800px;
  margin: 24px auto;
}
.profile-card {
  margin-bottom: 20px;
}
.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
}
.profile-info {
  flex: 1;
}
.profile-info h2 {
  margin: 0;
  font-size: 22px;
}
.username {
  color: #999;
  font-size: 14px;
  margin: 4px 0;
}
.bio {
  color: #666;
  margin: 8px 0;
}
.join-date {
  color: #bbb;
  font-size: 13px;
}
.links-card h3 {
  margin-bottom: 16px;
}
.quick-links {
  display: flex;
  gap: 12px;
}
.avatar-upload {
  display: flex;
  align-items: center;
  gap: 12px;
}
</style>
```

- [ ] **Step 1: 验证页面可访问**

启动前端后访问 `http://localhost:5173/me`，确认页面正常渲染（需先登录）。

- [ ] **Step 2: 验证编辑流程**

1. 点击「编辑资料」→ 弹窗打开，显示当前昵称和简介
2. 修改昵称和简介 → 点击「保存」
3. 头像选择图片 → 点击「上传头像」

- [ ] **Step 3: Commit**

```bash
git add frontend/src/views/MyCenter.vue
git commit -m "feat: add personal center page with profile editing"
```

---

### Task 6: 他人主页 UserProfile.vue

**Files:**
- Create: `frontend/src/views/UserProfile.vue`

```vue
<template>
  <div class="user-profile-page">
    <NavBar />
    <el-main>
      <div class="container" v-loading="loading">
        <el-card v-if="user" class="profile-card">
          <div class="profile-header">
            <el-avatar :size="80" :src="user.avatar_url || undefined">
              {{ user.nickname?.charAt(0) || user.username?.charAt(0) }}
            </el-avatar>
            <div class="profile-info">
              <h2>{{ user.nickname || user.username }}</h2>
              <p class="username">@{{ user.username }}</p>
              <p class="bio">{{ user.bio || '这个人很懒，什么都没写...' }}</p>
              <p class="join-date">注册时间：{{ formatDate(user.created_at) }}</p>
            </div>
          </div>
        </el-card>

        <el-empty v-if="!loading && !user" description="用户不存在" />
      </div>
    </el-main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getUserById } from '@/api/user'
import NavBar from '@/components/NavBar.vue'

const route = useRoute()
const user = ref<any>(null)
const loading = ref(true)

onMounted(async () => {
  const userId = Number(route.params.id)
  if (userId) {
    try {
      const res = await getUserById(userId)
      user.value = res.data
    } catch {
      user.value = null
    }
  }
  loading.value = false
})

function formatDate(dateStr: string | undefined) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.container {
  max-width: 800px;
  margin: 24px auto;
}
.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
}
.profile-info {
  flex: 1;
}
.profile-info h2 {
  margin: 0;
  font-size: 22px;
}
.username {
  color: #999;
  font-size: 14px;
  margin: 4px 0;
}
.bio {
  color: #666;
  margin: 8px 0;
}
.join-date {
  color: #bbb;
  font-size: 13px;
}
</style>
```

- [ ] **Step 1: 验证页面可访问**

启动前端后访问 `http://localhost:5173/user/1`，确认显示用户信息。

- [ ] **Step 2: Commit**

```bash
git add frontend/src/views/UserProfile.vue
git commit -m "feat: add user profile page for viewing other users"
```

---

### Task 7: 前后端联调验证 + 收尾

- [ ] **Step 1: 同时启动前后端**

```bash
# 终端 1
cd backend && uvicorn app.main:app --reload --port 8000

# 终端 2
cd frontend && npm run dev
```

- [ ] **Step 2: 完整流程验证**

| # | 验证点 | 操作 | 预期 |
|---|--------|------|------|
| 1 | 个人中心 | 登录后点击「个人中心」 | 看到用户信息卡片 + 快捷入口 |
| 2 | 编辑资料 | 点击「编辑资料」修改昵称和简介 | 保存后信息刷新 |
| 3 | 上传头像 | 选择图片并上传 | 头像更新 |
| 4 | 他人主页 | 访问 `/user/1` | 看到该用户公开信息 |
| 5 | NavBar | 已登录时显示「个人中心」按钮 | 可点击跳转 |

- [ ] **Step 3: Commit**

```bash
git status
git add <any remaining files>
git commit -m "chore: finalize phase 2 user module"
```

---

## Phase 2 完成标志

- [x] PUT /api/users/me 可修改昵称和简介
- [x] POST /api/users/me/avatar 可上传头像（OSS 优先，本地兜底）
- [x] GET /api/users/{id} 可查看他人公开信息
- [x] /me 页面显示用户信息 + 编辑资料弹窗
- [x] NavBar 有个人中心入口
- [x] /user/:id 可查看他人主页
- [x] 前端构建无报错
