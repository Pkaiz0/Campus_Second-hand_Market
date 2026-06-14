# Phase 6: 完善收尾 — 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development

**Goal:** 用户主页展示卖家商品 + 细节打磨

**Status:** ✅ 已完成（2026-06-14）

---

## 修改文件

| 文件 | 操作 | 说明 |
|------|------|------|
| `frontend/src/views/UserProfile.vue` | 修改 | 新增卖家在售商品 ProductCard 网格 |

## 改动内容

UserProfile.vue 在用户信息卡片下方增加了「TA 的在售商品」区域：
- 调用 `fetchProducts({ seller_id: userId })` 获取该用户的在售商品
- 使用 `ProductCard` 网格展示
- 加载状态 + 空态「该用户暂无在售商品」
- 容器宽度从 800px 扩大到 1000px 以容纳卡片网格

## 验证

| 测试 | 结果 |
|------|------|
| 商品详情 → 点击卖家卡片 → 跳转 `/user/:id` | ✅ |
| 用户主页显示卖家在售商品 | ✅ |
| 前端构建 | ✅ 886ms |
