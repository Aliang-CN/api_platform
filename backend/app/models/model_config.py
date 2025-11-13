"""
模型配置模型
"""
from sqlalchemy import Column, String, Integer, DateTime, Boolean, JSON, Numeric, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class ModelStatus(str, enum.Enum):
    """模型状态"""
    ONLINE = "online"    # 上架
    OFFLINE = "offline"  # 下架


class ModelConfig(Base):
    """模型配置表"""
    __tablename__ = "model_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 模型基本信息
    model_name = Column(String, nullable=False, index=True)  # 模型名称
    model_version = Column(String, nullable=True)  # 版本/规格
    model_type = Column(String, nullable=False)  # video/image
    description_zh = Column(Text, nullable=True)  # 中文描述
    description_en = Column(Text, nullable=True)  # 英文描述
    
    # 价格配置
    pricing_config = Column(JSON, nullable=True)  # 价格配置（JSON格式，支持统一价格或按分辨率）
    original_price_usd = Column(Numeric(10, 4), nullable=True)  # 原始价（USD）
    sale_price_usd = Column(Numeric(10, 4), nullable=True)  # 销售价（USD）
    discount = Column(Numeric(5, 2), nullable=True)  # 折扣（百分比）
    
    # 计费配置
    billing_unit = Column(String, nullable=False)  # 计价单位（秒/张/Token等）
    min_billing_unit = Column(Integer, default=1, nullable=False)  # 最小计费单位
    rounding_method = Column(String, default="ceil", nullable=False)  # 取整方式（ceil/round）
    
    # 能力配置
    capabilities = Column(JSON, nullable=True)  # 能力配置（JSON格式）
    
    # 渠道信息
    source_channel_id = Column(String, nullable=True)  # 来源渠道ID
    
    # 状态
    status = Column(SQLEnum(ModelStatus), default=ModelStatus.OFFLINE, nullable=False)
    
    # 版本化
    version = Column(Integer, default=1, nullable=False)  # 价目版本号
    effective_from = Column(DateTime, default=datetime.utcnow, nullable=False)  # 生效时间
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class PricingConfig(Base):
    """价格配置历史表（用于追溯）"""
    __tablename__ = "pricing_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    model_config_id = Column(Integer, ForeignKey("model_configs.id"), nullable=False)
    
    # 价格信息
    original_price_usd = Column(Numeric(10, 4), nullable=True)
    sale_price_usd = Column(Numeric(10, 4), nullable=True)
    discount = Column(Numeric(5, 2), nullable=True)
    pricing_config = Column(JSON, nullable=True)
    
    # 版本信息
    version = Column(Integer, nullable=False)
    effective_from = Column(DateTime, nullable=False)
    effective_to = Column(DateTime, nullable=True)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # 关联关系
    model_config = relationship("ModelConfig")

