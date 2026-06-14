# Phase 3: 商品模块 — 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现完整商品 CRUD（7 个 API 端点）+ 多图上传 + 带筛选分页的商品列表 + 5 个前端页面。

**Architecture:** 后端新增 3 个文件 + 修改 2 个；前端新增 6 个文件 + 修改 3 个。遵循 Phase 1/2 已有模式。

**Tech Stack:** FastAPI + SQLAlchemy 2.0 async + Pydantic v2 + Vue 3 + Element Plus + Pinia + Axios

**Status:** ✅ 已完成（2026-06-14）

---

## 背景

Phase 1/2 已完成用户模块（注册/登录/个人中心/头像）。已有 Product 模型（含枚举字段和关系），需要补全 schema/service/router 三层以及前端全部页面。

---

## API 端点设计

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/products` | 列表+筛选+分页 | ✗ |
| GET | `/api/products/{id}` | 详情（下架仅卖家可见） | ✗ |
| POST | `/api/products` | 发布商品 | ✓ |
| PUT | `/api/products/{id}` | 编辑（仅卖家，售出锁定） | ✓ |
| DELETE | `/api/products/{id}` | 删除（级联，仅卖家） | ✓ |
| POST | `/api/products/{id}/images` | 上传图片（最多 6 张） | ✓ |
| PATCH | `/api/products/{id}/status` | 变更状态 | ✓ |

---

## 任务清单

### 后端（4 tasks）

**Task 1: 商品 Pydantic Schema** — `backend/app/schemas/product.py`
- ProductCreate（title, description, price: Decimal, category, condition）
- ProductUpdate（全部可选）
- ProductStatusUpdate（status）
- ProductResponse（含 cover_image 计算字段 + 嵌套 SellerBrief）
- ProductDetailResponse

**Task 2: 文件服务扩展** — `backend/app/utils/file_service.py`
- 新增 `upload_product_image(file, user_id)` — folder="products"
- 创建 `uploads/products/` 目录

**Task 3: 商品业务逻辑层** — `backend/app/services/product.py`
- 7 个 CRUD 函数：create/update/delete/upload_images/change_status/get_detail/get_products
- 6 个辅助函数：枚举解析（422）、卖家校验（403）、售出锁定（400）、分页筛选

**Task 4: 商品路由 + 注册** — `backend/app/routers/products.py` + `__init__.py`
- 7 个端点，response_model 泛型包装
- 注册到 api_router，prefix="/products"

### 前端（8 tasks）

**Task 5: API 层 + Pinia Store** — `api/product.ts` + `stores/product.ts`
- 7 个 API 函数（FormData 用于图片上传）
- Pinia setup store：7 状态 + 7 操作

**Task 6: ProductCard 组件** — `components/ProductCard.vue`
- 封面图（200px）、标题/描述截断、分类/成色标签、价格、卖家信息
- hover 阴影 + 位移效果

**Task 7: 首页重写** — `views/Home.vue`
- 筛选栏（关键词/分类/成色/价格区间）+ CSS Grid 卡片 + 分页
- 支持 `?seller_id=` 参数（我的商品跳转）

**Task 8: 商品详情页** — `views/ProductDetail.vue`
- 480px 图库（主图+缩略图切换）、卖家卡片、状态标签
- 已售出警告、编辑按钮（仅卖家可见）、占位按钮

**Task 9: 发布商品页** — `views/PublishProduct.vue`
- 两步流程：表单创建 → 图片上传（最多 6 张，预览+移除）
- Element Plus 表单校验

**Task 10: 编辑商品页** — `views/ProductEdit.vue`
- 预填表单 + 保存 + 状态管理下拉 + 删除（ElMessageBox 确认）

**Task 11: 路由 + 我的商品** — `router/index.ts` + `views/MyCenter.vue`
- 新增 `/product/:id`、`/publish`、`/edit/:id`
- beforeEach 认证守卫
- 启用「我的商品」按钮

**Task 12: 全链路集成验证**
- 发布/列表/筛选/搜索/详情/编辑/状态/图片/删除/权限 全部通过 ✅

---

## 验证结果

| # | 测试项 | 结果 |
|---|--------|------|
| 1 | 发布商品（3 种分类） | ✅ 201 Created |
| 2 | 列表分页 | ✅ 正确 |
| 3 | 分类筛选 | ✅ 数码=2 |
| 4 | 关键词搜索（标题 LIKE） | ✅ |
| 5 | 价格区间筛选 | ✅ |
| 6 | 详情（含 seller） | ✅ |
| 7 | 编辑（卖家） | ✅ |
| 8 | 状态变更（在售→已预定） | ✅ |
| 9 | 图片上传 + 本地存储 | ✅ |
| 10 | 非卖家编辑 → 403 | ✅ |
| 11 | 删除（级联）→ 404 | ✅ |
| 12 | 前端构建 | ✅ 875ms |

---

## 后端代码结构

```
backend/app/
├── schemas/product.py      ← ProductCreate/Update/StatusUpdate/Response/DetailResponse + SellerBrief
├── services/product.py     ← 7 CRUD + 6 helpers (枚举解析/权限校验/分页筛选)
├── routers/products.py     ← 7 REST 端点
├── routers/__init__.py     ← 注册 products router
└── utils/file_service.py   ← +upload_product_image()
```

## 前端代码结构

```
frontend/src/
├── api/product.ts           ← 7 API 函数
├── stores/product.ts        ← Pinia store
├── components/ProductCard.vue ← 可复用卡片组件
├── views/
│   ├── Home.vue             ← 重写：商品网格+筛选+分页
│   ├── ProductDetail.vue    ← 图库+卖家卡片+状态
│   ├── PublishProduct.vue   ← 两步发布流程
│   └── ProductEdit.vue      ← 编辑+状态+删除
├── router/index.ts          ← 3 新路由 + auth guard
└── views/MyCenter.vue       ← 启用「我的商品」
```
