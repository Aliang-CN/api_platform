"""
API密钥相关Schema
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class APIKeyCreate(BaseModel):
    """创建API密钥"""
    name: Optional[str] = None  # 密钥名称（可选）


class APIKeyResponse(BaseModel):
    """API密钥响应"""
    id: int
    key_prefix: str  # 脱敏后的密钥
    is_active: bool
    created_at: datetime
    last_used_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class APIKeyCreateResponse(BaseModel):
    """创建API密钥响应（仅展示一次）"""
    id: int
    api_key: str  # 完整密钥，仅此一次可见
    key_prefix: str
    created_at: datetime
    warning: str = "请妥善保管此API Key，创建后将无法再次查看"


class APIKeyUpdate(BaseModel):
    """更新API密钥"""
    is_active: Optional[bool] = None

