"""
用户相关Schema
"""
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional
from app.models.user import UserStatus


class UserCreate(BaseModel):
    """用户注册"""
    email: EmailStr
    password: str = Field(..., min_length=8, description="密码至少8位，需包含大小写字母和数字")


class UserLogin(BaseModel):
    """用户登录"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """用户信息响应"""
    id: int
    uuid: str
    email: str
    status: UserStatus
    created_at: datetime
    last_login_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        use_enum_values = True


class UserUpdate(BaseModel):
    """用户信息更新"""
    status: Optional[UserStatus] = None


class TokenResponse(BaseModel):
    """Token响应"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

