"""
计费服务
"""
from sqlalchemy.orm import Session
from decimal import Decimal
from typing import Optional
from app.models.job import Job, JobStatus
from app.models.credit_transaction import CreditTransaction, TransactionType, CreditType
from app.models.model_config import ModelConfig
from app.core.config import settings
from datetime import datetime
import math


def calculate_job_cost(
    model_config: ModelConfig,
    duration: Optional[int] = None,
    images: Optional[int] = None,
    resolution: Optional[str] = None
) -> Decimal:
    """计算作业费用"""
    # 获取价格配置
    if model_config.pricing_config and isinstance(model_config.pricing_config, dict):
        # 按分辨率定价
        if resolution and resolution in model_config.pricing_config:
            price_usd = Decimal(str(model_config.pricing_config[resolution]))
        else:
            # 使用第一个价格或默认价格
            price_usd = Decimal(str(list(model_config.pricing_config.values())[0]))
    else:
        # 统一价格
        price_usd = model_config.sale_price_usd or Decimal("0")
    
    # 计算积分价格
    credits_per_unit = price_usd * settings.USD_TO_CREDITS_RATE
    
    # 计算用量
    if model_config.billing_unit == "秒":
        usage = duration or 1
    elif model_config.billing_unit == "张":
        usage = images or 1
    else:
        usage = 1
    
    # 取整
    if model_config.rounding_method == "ceil":
        usage = math.ceil(usage)
    else:
        usage = round(usage)
    
    # 最小计费单位
    usage = max(usage, model_config.min_billing_unit)
    
    # 计算总费用
    total_credits = credits_per_unit * usage
    
    return total_credits


def pre_charge_credits(
    db: Session,
    user_id: int,
    job_id: int,
    credits: Decimal
) -> bool:
    """预扣积分"""
    # 检查余额
    from app.api.v1.credits import get_credit_balance
    # TODO: 实现余额检查逻辑
    
    # 创建预扣记录（负数）
    transaction = CreditTransaction(
        user_id=user_id,
        transaction_type=TransactionType.DEDUCTION,
        credit_type=CreditType.FORMAL,  # 优先使用测试积分
        credits=-credits,
        remark=f"作业预扣：job_id={job_id}",
    )
    db.add(transaction)
    db.commit()
    
    return True


def finalize_job_billing(
    db: Session,
    job: Job,
    actual_usage: Optional[dict] = None
) -> None:
    """完成作业计费（根据实际用量）"""
    # 获取模型配置
    model_config = db.query(ModelConfig).filter(
        ModelConfig.model_name == job.model_name,
        ModelConfig.status == "online"
    ).first()
    
    if not model_config:
        # 如果模型配置不存在，全额退款
        refund_credits(db, job)
        return
    
    # 计算实际费用
    actual_credits = calculate_job_cost(
        model_config,
        duration=actual_usage.get("seconds") if actual_usage else job.usage_seconds,
        images=actual_usage.get("images") if actual_usage else job.usage_images,
        resolution=job.resolution
    )
    
    # 更新作业费用
    job.charge_credits = actual_credits
    
    # 如果实际费用小于预扣费用，退回差额
    if actual_credits < job.pre_charge_credits:
        refund_amount = job.pre_charge_credits - actual_credits
        job.refund_credits = refund_amount
        
        # 创建退款记录
        transaction = CreditTransaction(
            user_id=job.user_id,
            transaction_type=TransactionType.REFUND,
            credit_type=CreditType.FORMAL,
            credits=refund_amount,
            remark=f"作业退款：job_id={job.job_id}",
        )
        db.add(transaction)
    
    db.commit()


def refund_credits(db: Session, job: Job) -> None:
    """全额退款（作业失败时）"""
    if job.pre_charge_credits > 0:
        job.refund_credits = job.pre_charge_credits
        job.charge_credits = Decimal("0")
        
        # 创建退款记录
        transaction = CreditTransaction(
            user_id=job.user_id,
            transaction_type=TransactionType.REFUND,
            credit_type=CreditType.FORMAL,
            credits=job.pre_charge_credits,
            remark=f"作业失败退款：job_id={job.job_id}",
        )
        db.add(transaction)
        db.commit()

