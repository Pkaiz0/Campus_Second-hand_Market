# Phase 4: 互动模块（评论、收藏、点赞）— 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development

**Goal:** 实现评论 CRUD + 收藏/点赞 toggle + 6 个 API 端点 + 前端交互 UI + 「我的收藏」页面

**Architecture:** 后端新建 2 文件、修改 3 文件；前端新建 2 文件、修改 5 文件

**Tech Stack:** FastAPI + SQLAlchemy 2.0 async + Pydantic v2 + Vue 3 + Element Plus + Pinia + Axios

**Status:** ✅ 已完成（2026-06-14）

---

## API 端点

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/products/{id}/comments` | 评论列表（分页，含用户信息） | ✗ |
| POST | `/api/products/{id}/comments` | 发表评论（在售/已预定商品） | ✓ |
| DELETE | `/api/comments/{id}` | 删除评论（作者/卖家） | ✓ |
| POST | `/api/products/{id}/favorite` | toggle 收藏 | ✓ |
| GET | `/api/users/me/favorites` | 我的收藏（含嵌套商品数据） | ✓ |
| POST | `/api/products/{id}/like` | toggle 点赞（返回最新计数） | ✓ |

## 任务清单

### Backend

**Task 1: 互动 Schemas** ✅ — `schemas/interaction.py`
- CommentCreate, CommenterBrief, CommentResponse, FavoriteResponse, LikeResponse

**Task 2: Product Schema 更新** ✅ — `schemas/product.py`
- ProductResponse 增加 comment_count/favorite_count/like_count/is_favorited/is_liked

**Task 3: 互动服务层** ✅ — `services/interaction.py` + `services/product.py`
- 6 个交互服务函数 + product 服务 count 子查询

**Task 4: 互动路由** ✅ — `routers/interaction.py` + `routers/__init__.py`
- 6 个端点注册到 api_router

### Frontend

**Task 5: API 层** ✅ — `api/interaction.ts`
**Task 6: Store 更新** ✅ — `stores/product.ts`（评论状态 + 5 个操作）
**Task 7: ProductDetail 激活** ✅ — 真实收藏/点赞按钮 + 完整评论区
**Task 8: ProductCard 更新** ✅ — like_count 徽章
**Task 9: MyCenter 启用** ✅ — 「我的收藏」按钮
**Task 10: 我的收藏页** ✅ — `MyFavorites.vue`
**Task 11: 路由更新** ✅ — `/me/favorites` 路由
**Task 12: 集成验证** ✅ — 全部通过

## 验证结果

| # | 测试 | 结果 |
|---|------|------|
| 1 | 评论列表（公开） | ✅ 200 |
| 2 | 发表评论（201） | ✅ |
| 3 | 删除自己的评论 | ✅ |
| 4 | 无权删除他人评论（403） | ✅ |
| 5 | 未登录发表（401） | ✅ |
| 6 | toggle 点赞（计数正确） | ✅ |
| 7 | toggle 收藏 | ✅ |
| 8 | 我的收藏列表 | ✅ |
| 9 | 商品详情含互动统计 | ✅ |
| 10 | 前端构建 | ✅ 743ms 零错误 |
