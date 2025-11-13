"""
操作审计模型
"""
from sqlalchemy import Column, String, Integer, DateTime, Enum as SQLEnum, Text
from datetime import datetime
import enum
from app.core.database import Base


class AuditAction(str, enum.Enum):
    """审计动作类型"""
    GIFT_POINTS = "GIFT_POINTS"          # 赠送测试积分
    PRICING_CREATE = "PRICING_CREATE"    # 新增价格配置
    PRICING_UPDATE = "PRICING_UPDATE"    # 更新价格配置
    # 后续版本可扩展更多动作类型


class AuditLog(Base):
    """操作审计表"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 操作信息
    action = Column(SQLEnum(AuditAction), nullable=False, index=True)
    target = Column(String, nullable=False)  # 目标对象（用户ID、模型/规格等）
    remark = Column(Text, nullable=False)  # 备注（必填）
    
    # 操作者信息
    operator_id = Column(Integer, nullable=False)  # 操作员ID
    operator_email = Column(String, nullable=True)  # 操作员邮箱（冗余，便于查询）
    
    # 请求信息
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

