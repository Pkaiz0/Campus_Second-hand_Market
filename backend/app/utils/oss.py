"""阿里云 OSS 上传工具"""

import uuid
from pathlib import Path

import oss2
from fastapi import UploadFile

from app.config import settings


# 识别为「未配置」的占位值
_PLACEHOLDER_VALUES = {"", "your-access-key-id", "your-access-key-secret"}


def _get_bucket():
    """获取 OSS Bucket 实例（配置缺失或为占位值时返回 None）"""
    key_id = settings.oss_access_key_id
    key_secret = settings.oss_access_key_secret
    bucket_name = settings.oss_bucket_name

    # 任一为空或为占位值 → 视为未配置
    if key_id in _PLACEHOLDER_VALUES or key_secret in _PLACEHOLDER_VALUES or not bucket_name:
        return None

    auth = oss2.Auth(key_id, key_secret)
    return oss2.Bucket(auth, settings.oss_endpoint, bucket_name)


async def upload_to_oss(file: UploadFile, folder: str = "avatars") -> str | None:
    """上传文件到 OSS，返回 URL；配置缺失或上传失败返回 None"""
    bucket = _get_bucket()
    if bucket is None:
        return None

    ext = Path(file.filename).suffix if file.filename else ".jpg"
    object_name = f"{folder}/{uuid.uuid4().hex}{ext}"

    content = await file.read()
    await file.seek(0)  # 重置指针，方便后续兜底

    try:
        bucket.put_object(object_name, content)
    except Exception:
        # OSS 上传失败（网络异常、认证失败等），返回 None 触发本地兜底
        return None

    # 拼接公开访问 URL
    url = f"https://{settings.oss_bucket_name}.{settings.oss_endpoint}/{object_name}"
    return url
