"""AI 服务 —— MiMo Vision 智能发布助手"""

import json
import asyncio

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from app.config import settings


def _get_llm() -> ChatOpenAI:
    if not settings.mimo_api_key:
        raise ValueError("未配置 MIMO_API_KEY，请在 .env 文件中设置")
    return ChatOpenAI(
        model="mimo-v2.5",
        api_key=settings.mimo_api_key,
        base_url="https://api.xiaomimimo.com/v1",
    )


async def suggest_product(image_data: str, hint: str = "") -> dict:
    """根据商品图片生成标题、描述、分类、成色建议

    Args:
        image_data: 图片的 base64 数据 或 URL
        hint: 用户提供的商品名称提示（可选）

    Returns:
        {"title": "...", "description": "...", "category": "...", "condition": "..."}
    """
    hint_text = f"\n用户提示：这件商品是「{hint}」，请优先参考此信息。" if hint else ""

    prompt = f"""你是一个二手商品发布助手。请仔细观察这张商品图片，帮我生成以下信息：{hint_text}

1. **title**：商品标题（简洁有力，15字以内，包含品牌/型号等关键信息）
2. **description**：商品描述（商品描述（80-150字，80-150字，包含品牌、型号、成色、使用情况等，语气亲切自然，适合校园二手交易,不要用"同学你好"等问候语）
3. **category**：商品分类（只能从以下选项中选一个：数码、教材、服饰、宿舍用品、运动、美妆、其他）
4. **condition**：成色（只能从以下选项中选一个：全新、几乎全新、轻微使用痕迹、明显使用痕迹）

请严格按照以下 JSON 格式返回，不要包含任何其他文字：
{{"title": "xxx", "description": "xxx", "category": "xxx", "condition": "xxx"}}"""

    llm = _get_llm()

    # 构建图片内容
    if image_data.startswith("data:"):
        # base64 格式: data:image/jpeg;base64,/9j/4AAQ...
        image_content = {"type": "image_url", "image_url": {"url": image_data}}
    else:
        # 普通 URL
        image_content = {"type": "image_url", "image_url": {"url": image_data}}

    message = HumanMessage(
        content=[
            {"type": "text", "text": prompt},
            image_content,
        ]
    )

    # 带重试的请求
    response = None
    for attempt in range(3):
        try:
            print(f"[AI] 第{attempt+1}次请求，模型: {llm.model_name}")
            print(f"[AI] 图片数据长度: {len(image_data)} 字符")
            response = await llm.ainvoke([message])
            print(f"[AI] 请求成功，响应类型: {type(response).__name__}")
            break
        except Exception as e:
            print(f"[AI] 第{attempt+1}次失败: {type(e).__name__}: {e}")
            if attempt < 2:
                await asyncio.sleep(3)
                continue
            raise

    if response is None:
        raise ValueError("AI 服务繁忙，请稍后再试")

    # 解析 JSON 响应
    try:
        # response 是 AIMessage 对象，取 content 字符串
        text = response.content.strip()
        # 如果响应被包裹在 ```json ... ``` 中
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        result = json.loads(text)

        # 验证字段
        valid_categories = {"数码", "教材", "服饰", "宿舍用品", "运动", "美妆", "其他"}
        valid_conditions = {"全新", "几乎全新", "轻微使用痕迹", "明显使用痕迹"}

        return {
            "title": str(result.get("title", ""))[:50],
            "description": str(result.get("description", ""))[:500],
            "category": result.get("category", "其他") if result.get("category") in valid_categories else "其他",
            "condition": result.get("condition", "几乎全新") if result.get("condition") in valid_conditions else "几乎全新",
        }
    except (json.JSONDecodeError, KeyError):
        # JSON 解析失败，返回默认值
        return {
            "title": "二手商品",
            "description": "品质优良，欢迎咨询。",
            "category": "其他",
            "condition": "几乎全新",
        }


# ── 寻物小助手：对话式商品搜索 ──

async def parse_search_query(user_message: str, history: list = None) -> dict:
    """用 AI 解析用户的自然语言搜索请求，提取结构化搜索参数

    Args:
        user_message: 用户当前消息
        history: 对话历史 [{"role": "user/assistant", "content": "..."}]

    Returns:
        {"keyword": "...", "category": "...", "min_price": N, "max_price": N, "condition": "..."}
    """
    # 构造对话历史上下文
    history_text = ""
    if history:
        for h in history[-6:]:
            role = "用户" if h.get("role") == "user" else "助手"
            history_text += f"\n{role}：{h.get('content', '')}"

    prompt = f"""你是一个校园二手交易平台的智能助手。你有两个能力：
1. 帮用户搜索商品（从对话中提取搜索参数）
2. 和用户进行日常聊天

对话历史：{history_text}

用户最新消息：「{user_message}」

如果用户是在找商品，请提取搜索参数并返回 JSON：
{{"intent": "search", "keyword": "xxx", "category": null, "min_price": null, "max_price": null, "condition": null}}

参数说明：
- keyword：搜索关键词（商品名称或品牌）
- category：商品分类（只能选：数码、教材、服饰、宿舍用品、运动、美妆、其他，没有提到返回 null）
- min_price：最低价格（数字，没有提到返回 null）
- max_price：最高价格（数字，没有提到返回 null）
- condition：成色（没有提到返回 null）

如果用户是在聊天（问候、闲聊、倾诉等），返回：
{{"intent": "chat", "reply": "你的回复内容"}}

严格按 JSON 格式返回，不要包含其他文字。"""

    llm = _get_llm()
    messages = [HumanMessage(content=prompt)]

    # 带重试
    response = None
    for attempt in range(3):
        try:
            response = await llm.ainvoke(messages)
            break
        except Exception as e:
            if attempt < 2:
                await asyncio.sleep(2)
                continue
            raise

    if response is None:
        raise ValueError("AI 服务繁忙")

    text = response.content.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]

    try:
        result = json.loads(text)
        intent = result.get("intent", "search")

        if intent == "chat":
            # 聊天意图，直接返回回复
            return {"intent": "chat", "reply": result.get("reply", "")}

        # 搜索意图
        return {
            "intent": "search",
            "keyword": result.get("keyword"),
            "category": result.get("category"),
            "min_price": result.get("min_price"),
            "max_price": result.get("max_price"),
            "condition": result.get("condition"),
        }
    except json.JSONDecodeError:
        return {"intent": "search", "keyword": user_message, "category": None, "min_price": None, "max_price": None, "condition": None}


async def format_search_reply(user_message: str, products: list, history: list = None) -> str:
    """用 AI 把搜索结果组织成自然语言回复"""
    if not products:
        return f"抱歉，没有找到「{user_message}」相关的商品。你可以换个关键词试试，比如描述得更具体一些。"

    # 构造商品摘要
    items_text = ""
    for i, p in enumerate(products[:5], 1):
        items_text += f"\n{i}. {p['title']} - ¥{p['price']}（{p['category']}，{p['condition']}）"

    # 对话历史上下文
    history_text = ""
    if history:
        for h in history[-4:]:
            role = "用户" if h.get("role") == "user" else "助手"
            history_text += f"\n{role}：{h.get('content', '')}"

    prompt = f"""对话历史：{history_text}

用户想找：「{user_message}」

找到以下商品：{items_text}

请用简洁友好的语言回复用户（50字以内），概括找到了什么，提醒用户可以点击查看详情。不要用"同学"称呼。"""

    llm = _get_llm()
    message = HumanMessage(content=prompt)

    try:
        response = await llm.ainvoke([message])
        return response.content.strip()
    except Exception:
        return f"为你找到 {len(products)} 件相关商品，点击查看详情。"
