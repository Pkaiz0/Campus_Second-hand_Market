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
