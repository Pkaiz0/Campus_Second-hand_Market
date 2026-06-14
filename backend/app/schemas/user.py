"""用户相关 Pydantic Schema"""

from datetime import datetime

from pydantic import BaseModel, Field


class UserRegister(BaseModel):
    """注册请求"""
    username: str = Field(min_length=3, max_length=50, description="用户名")
    password: str = Field(min_length=6, max_length=100, description="密码")


class UserLogin(BaseModel):
    """登录请求"""
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=100)


class UserUpdate(BaseModel):
    """修改个人资料请求"""
    nickname: str | None = Field(None, min_length=1, max_length=50, description="昵称")
    bio: str | None = Field(None, max_length=200, description="个人简介")


class UserResponse(BaseModel):
    """用户信息响应（公开字段）"""
    id: int
    username: str
    nickname: str | None = None
    avatar_url: str | None = None
    bio: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """登录成功返回的 token"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
