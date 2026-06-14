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
