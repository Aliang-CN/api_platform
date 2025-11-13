"""
积分交易模型
"""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Enum as SQLEnum, Numeric, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class TransactionType(str, enum.Enum):
    """交易类型"""
    RECHARGE = "recharge"      # 充值
    DEDUCTION = "deduction"    # 扣费
    REFUND = "refund"          # 退款
    ADJUSTMENT = "adjustment"  # 调账
    GIFT = "gift"             # 赠送（测试积分）


class CreditType(str, enum.Enum):
    """积分类型"""
    TEST = "test"      # 测试积分
    FORMAL = "formal"  # 正式积分


class CreditTransaction(Base):
    """积分交易表"""
    __tablename__ = "credit_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 交易信息
    transaction_type = Column(SQLEnum(TransactionType), nullable=False)
    credit_type = Column(SQLEnum(CreditType), default=CreditType.FORMAL, nullable=False)
    amount_usd = Column(Numeric(10, 2), nullable=True)  # 金额（USD）
    credits = Column(Numeric(10, 2), nullable=False)  # 积分数量
    
    # 关联信息
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)  # 关联作业（如果是扣费）
    transfer_receipt = Column(String, nullable=True)  # 转账凭证号
    remark = Column(Text, nullable=True)  # 备注
    
    # 操作信息
    operator_id = Column(Integer, nullable=True)  # 操作员ID（管理员）
    expires_at = Column(DateTime, nullable=True)  # 过期时间（测试积分）
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # 关联关系
    user = relationship("User", back_populates="credit_transactions")
    job = relationship("Job", foreign_keys=[job_id], post_update=True)

