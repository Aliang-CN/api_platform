"""
模型配置相关Schema
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal
from app.models.model_config import ModelStatus


class ModelConfigCreate(BaseModel):
    """创建模型配置"""
    model_name: str
    model_version: Optional[str] = None
    model_type: str  # video/image
    description_zh: Optional[str] = None
    description_en: Optional[str] = None
    pricing_config: Optional[Dict[str, Any]] = None  # JSON格式价格配置
    original_price_usd: Optional[Decimal] = None
    sale_price_usd: Optional[Decimal] = None
    discount: Optional[Decimal] = None
    billing_unit: str = "秒"
    min_billing_unit: int = 1
    rounding_method: str = "ceil"
    capabilities: Optional[Dict[str, Any]] = None  # JSON格式能力配置
    source_channel_id: Optional[str] = None
    status: ModelStatus = ModelStatus.OFFLINE


class ModelConfigResponse(BaseModel):
    """模型配置响应"""
    id: int
    model_name: str
    model_version: Optional[str] = None
    model_type: str
    description_zh: Optional[str] = None
    description_en: Optional[str] = None
    pricing_config: Optional[Dict[str, Any]] = None
    original_price_usd: Optional[Decimal] = None
    sale_price_usd: Optional[Decimal] = None
    discount: Optional[Decimal] = None
    billing_unit: str
    min_billing_unit: int
    rounding_method: str
    capabilities: Optional[Dict[str, Any]] = None
    source_channel_id: Optional[str] = None
    status: ModelStatus
    version: int
    effective_from: datetime
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ModelConfigUpdate(BaseModel):
    """更新模型配置"""
    model_name: Optional[str] = None
    model_version: Optional[str] = None
    description_zh: Optional[str] = None
    description_en: Optional[str] = None
    pricing_config: Optional[Dict[str, Any]] = None
    original_price_usd: Optional[Decimal] = None
    sale_price_usd: Optional[Decimal] = None
    discount: Optional[Decimal] = None
    billing_unit: Optional[str] = None
    min_billing_unit: Optional[int] = None
    rounding_method: Optional[str] = None
    capabilities: Optional[Dict[str, Any]] = None
    source_channel_id: Optional[str] = None
    status: Optional[ModelStatus] = None

