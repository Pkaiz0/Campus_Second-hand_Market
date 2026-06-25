"""AI 模块 API 路由"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.services.ai import suggest_product, parse_search_query, format_search_reply
from app.services.product import get_products
from app.utils.deps import get_current_user, get_current_user_optional
from app.schemas.common import ResponseModel

router = APIRouter(prefix="/ai", tags=["AI 助手"])


class SuggestRequest(BaseModel):
    """AI 建议请求（支持图片 URL 或 base64）"""
    image_data: str
    hint: str = ""


class SuggestResponse(BaseModel):
    """AI 建议响应"""
    title: str
    description: str
    category: str
    condition: str


class SearchRequest(BaseModel):
    """寻物搜索请求"""
    message: str
    history: list = []


class SearchProductItem(BaseModel):
    """搜索结果中的商品"""
    id: int
    title: str
    price: float
    category: str
    condition: str
    images: list | None = None


class SearchResponse(BaseModel):
    """寻物搜索响应"""
    reply: str
    products: list[SearchProductItem]


@router.post("/suggest", response_model=ResponseModel[SuggestResponse])
async def get_suggestion(
    data: SuggestRequest,
    current_user: User = Depends(get_current_user),
):
    """根据商品图片智能生成标题、描述、分类、成色"""
    try:
        result = await suggest_product(data.image_data, data.hint)
        return ResponseModel(data=SuggestResponse(**result))
    except ValueError as e:
        print(f"[AI] 配置错误: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        print(f"[AI] 分析失败: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"AI 分析失败: {str(e)}")


@router.post("/search", response_model=ResponseModel[SearchResponse])
async def search_with_ai(
    data: SearchRequest,
    current_user: User | None = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    """寻物小助手：用自然语言搜索商品"""
    try:
        # 1. AI 解析意图（带对话历史）
        params = await parse_search_query(data.message, data.history)
        print(f"[AI] 解析结果: {params}")

        # 如果是聊天意图，直接返回回复
        if params.get("intent") == "chat":
            return ResponseModel(data=SearchResponse(
                reply=params.get("reply", ""),
                products=[],
            ))

        # 2. 搜索意图，查询数据库
        result = await get_products(
            db=db,
            page=1,
            page_size=5,
            keyword=params.get("keyword"),
            category=params.get("category"),
            condition=params.get("condition"),
            min_price=params.get("min_price"),
            max_price=params.get("max_price"),
            current_user_id=current_user.id if current_user else None,
        )

        # 3. 构造商品列表
        products = []
        for item in result.items:
            products.append(SearchProductItem(
                id=item.id,
                title=item.title,
                price=float(item.price),
                category=item.category,
                condition=item.condition,
                images=item.images or [],
            ))

        # 4. AI 生成回复
        reply = await format_search_reply(data.message, [p.model_dump() for p in products], data.history)

        return ResponseModel(data=SearchResponse(reply=reply, products=products))

    except Exception as e:
        print(f"[AI] 搜索失败: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")
