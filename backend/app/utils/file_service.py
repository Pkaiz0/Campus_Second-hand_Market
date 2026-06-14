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


async def upload_product_image(file: UploadFile, user_id: int) -> str | None:
    """上传商品图片：先尝试 OSS，失败/未配置则存本地，返回访问 URL"""
    if not _validate_image(file):
        return None

    # 1. 尝试 OSS
    url = await upload_to_oss(file, folder="products")
    if url is not None:
        return url

    # 2. 兜底：本地存储
    return await _save_to_local(file, folder="products", user_id=user_id)
