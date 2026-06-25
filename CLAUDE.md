# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Campus Second-hand Market (校园二手交易平台) — a full-stack marketplace for college students to buy/sell used items, with real-time chat.

## Tech Stack

| Layer | Stack |
|-------|-------|
| Frontend | Vue 3.5 + TypeScript, Vite 8, Element Plus 2.14, Pinia 3, Vue Router 5, Axios |
| Backend | FastAPI 0.115 (async), SQLAlchemy 2.0 (async), aiomysql, Alembic, Pydantic 2 |
| Auth | JWT (python-jose) + bcrypt (passlib), tokens in localStorage |
| Real-time | Native WebSocket via FastAPI, Vite proxies `/ws` to backend |
| Storage | Aliyun OSS (primary) with local disk fallback (`uploads/`) |
| Database | MySQL (async via aiomysql) |

## Development Commands

### Frontend (run from `frontend/`)
```bash
npm install          # install dependencies
npm run dev          # dev server on port 5173
npm run build        # production build (vue-tsc + vite build)
npm run test:unit    # vitest unit tests
npm run test:e2e     # playwright e2e tests
npm run lint         # eslint + oxlint
```

### Backend (run from `backend/`)
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000   # dev server
alembic upgrade head                          # run migrations
alembic revision --autogenerate -m "desc"     # create migration
```

### Environment
Copy `backend/.env.example` to `backend/.env` and configure `DATABASE_URL`, JWT secret, and optional OSS credentials.

## Architecture

### Request Flow (REST)
Vue component → Pinia store action → API function (Axios, auto-attaches JWT) → Vite proxy (`/api/*` → `:8000`) → FastAPI router → Service layer (business logic + async SQLAlchemy) → MySQL

### Request Flow (WebSocket)
`useWebSocket` composable → `ws://localhost:5173/ws/chat/{id}?token=...` → Vite proxy → FastAPI WS endpoint → `ConnectionManager` singleton → messages persisted via `chat.save_message`, pushed to recipient

### Backend Layers (`backend/app/`)
- **routers/** — thin HTTP/WS endpoint definitions, aggregated under `/api` prefix via `__init__.py`
- **services/** — business logic, ORM queries, authorization checks
- **models/** — SQLAlchemy ORM models (7 tables: User, Product, Comment, Favorite, Like, Conversation, Message)
- **schemas/** — Pydantic request/response models
- **utils/** — `security.py` (JWT/bcrypt), `deps.py` (`get_current_user` dependency), `file_service.py` (OSS + local upload), `oss.py`
- **websocket/** — `ConnectionManager` maps `user_id → Set[WebSocket]` for multi-device support

### Frontend Structure (`frontend/src/`)
- **api/** — Axios instance (`/api` baseURL, JWT interceptor, error toast) + domain modules (user, product, interaction, chat)
- **stores/** — Pinia Composition API stores: `useAuthStore` (JWT + user), `useProductStore` (products + comments + favorites/likes), `useChatStore` (conversations + WebSocket messages)
- **composables/** — `useWebSocket` (native WS wrapper with pub/sub), `useAuth` (auth flows with router navigation)
- **router/** — 11 lazy-loaded routes; `beforeEach` guard protects auth-required routes (publish, edit, favorites, chat)
- **views/** — page components
- **components/** — shared UI components

### Key Patterns
- All API responses use `{ code: 200, data: ..., message: ... }` envelope; Axios interceptor rejects non-200
- Product images stored as JSON array (max 6 URLs), uploaded via `file_service` (OSS → local fallback)
- Product enums use Chinese string values: `ProductCategory` (数码/教材/服饰/宿舍用品/运动/美妆), `ProductCondition`, `ProductStatus`
- WebSocket auth uses token query param (not Bearer header)
- Favorite and Like have unique constraints per (user_id, product_id) — toggling creates/deletes

## Conventions
- Backend: Python type hints on all functions, async/await throughout
- Frontend: Vue `<script setup lang="ts">`, Composition API only (no Options API)
- Path alias: `@/*` maps to `frontend/src/*`
- Dev proxy: Vite handles `/api`, `/static`, `/ws` routing to backend — never hardcode `localhost:8000` in frontend code
