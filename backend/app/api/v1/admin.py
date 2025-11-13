"""
管理后台API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta
from app.core.database import get_db
from app.core.config import settings
from app.models.user import User, UserStatus
from app.models.job import Job
from app.models.credit_transaction import CreditTransaction, TransactionType, CreditType
from app.models.model_config import ModelConfig, ModelStatus, PricingConfig
from app.models.audit_log import AuditLog, AuditAction
from app.api.v1.auth import get_current_user
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.credit import CreditTransactionResponse
from app.schemas.model import ModelConfigCreate, ModelConfigResponse, ModelConfigUpdate
from app.schemas.audit import AuditLogResponse
from app.core.security import get_password_hash
from decimal import Decimal
import pandas as pd
import io

router = APIRouter()


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """要求管理员权限（TODO: 实现角色权限系统）"""
    # MVP阶段：所有登录用户都可以访问管理后台
    # 后续版本需要实现角色权限系统
    return current_user


@router.get("/dashboard/stats")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取Dashboard统计"""
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = datetime.utcnow().replace(hour=23, minute=59, second=59, microsecond=999999)
    
    # 今日请求数
    today_requests = db.query(func.count(Job.id)).filter(
        Job.created_at >= today_start,
        Job.created_at <= today_end
    ).scalar() or 0
    
    # 今日收入（USD）
    today_income = db.query(func.sum(CreditTransaction.amount_usd)).filter(
        CreditTransaction.created_at >= today_start,
        CreditTransaction.created_at <= today_end,
        CreditTransaction.transaction_type == TransactionType.RECHARGE,
        CreditTransaction.credit_type == CreditType.FORMAL
    ).scalar() or Decimal("0")
    
    return {
        "today_requests": today_requests,
        "today_income_usd": float(today_income),
    }


@router.get("/users", response_model=List[UserResponse])
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    email: Optional[str] = None,
    user_id: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """用户列表"""
    query = db.query(User)
    
    if email:
        query = query.filter(User.email.ilike(f"%{email}%"))
    if user_id:
        query = query.filter(User.uuid == user_id)
    
    users = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return users


@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """更新用户（启用/禁用）"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    if user_data.status:
        user.status = user_data.status
    
    db.commit()
    db.refresh(user)
    return user


@router.post("/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: int,
    new_password: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """重置用户密码"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    user.hashed_password = get_password_hash(new_password)
    db.commit()
    
    return {"message": "密码已重置"}


@router.post("/credits/recharge")
async def recharge_credits(
    user_id: int,
    amount_usd: Decimal,
    transfer_receipt: Optional[str] = None,
    remark: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """单用户充值"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    # 计算积分（1 USD = 100 积分）
    credits = amount_usd * settings.USD_TO_CREDITS_RATE
    
    # 创建充值记录
    transaction = CreditTransaction(
        user_id=user_id,
        transaction_type=TransactionType.RECHARGE,
        credit_type=CreditType.FORMAL,
        amount_usd=amount_usd,
        credits=credits,
        transfer_receipt=transfer_receipt,
        remark=remark or f"管理员充值：{admin.email}",
        operator_id=admin.id,
    )
    db.add(transaction)
    db.commit()
    
    return {"message": "充值成功", "credits": float(credits)}


@router.post("/credits/recharge/batch", response_model=dict)
async def batch_recharge_credits(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """批量充值（Excel导入）"""
    # 读取Excel文件
    contents = await file.read()
    df = pd.read_excel(io.BytesIO(contents))
    
    # 验证列
    required_columns = ["user_id", "amount_usd"]
    if not all(col in df.columns for col in required_columns):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Excel文件必须包含列：{', '.join(required_columns)}",
        )
    
    results = {"success": 0, "failed": 0, "errors": []}
    
    for idx, row in df.iterrows():
        try:
            user_id = int(row["user_id"])
            amount_usd = Decimal(str(row["amount_usd"]))
            transfer_receipt = str(row.get("transfer_receipt", "")) if "transfer_receipt" in row else None
            remark = str(row.get("remark", "")) if "remark" in row else None
            
            # 检查用户是否存在
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                results["failed"] += 1
                results["errors"].append(f"第{idx+2}行：用户ID {user_id} 不存在")
                continue
            
            # 创建充值记录
            credits = amount_usd * settings.USD_TO_CREDITS_RATE
            transaction = CreditTransaction(
                user_id=user_id,
                transaction_type=TransactionType.RECHARGE,
                credit_type=CreditType.FORMAL,
                amount_usd=amount_usd,
                credits=credits,
                transfer_receipt=transfer_receipt,
                remark=remark or f"批量充值：{admin.email}",
                operator_id=admin.id,
            )
            db.add(transaction)
            results["success"] += 1
        except Exception as e:
            results["failed"] += 1
            results["errors"].append(f"第{idx+2}行：{str(e)}")
    
    db.commit()
    return results


@router.post("/credits/gift")
async def gift_test_credits(
    user_id: int,
    credits: Decimal,
    expires_days: int = 30,
    remark: str = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """赠送测试积分"""
    if not remark:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="备注为必填项",
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    # 创建赠送记录
    transaction = CreditTransaction(
        user_id=user_id,
        transaction_type=TransactionType.GIFT,
        credit_type=CreditType.TEST,
        credits=credits,
        remark=remark,
        operator_id=admin.id,
        expires_at=datetime.utcnow() + timedelta(days=expires_days),
    )
    db.add(transaction)
    
    # 记录审计日志
    audit_log = AuditLog(
        action=AuditAction.GIFT_POINTS,
        target=f"u_{user_id}",
        remark=remark,
        operator_id=admin.id,
        operator_email=admin.email,
    )
    db.add(audit_log)
    
    db.commit()
    
    return {"message": "测试积分赠送成功", "credits": float(credits)}


@router.get("/credits/transactions", response_model=List[CreditTransactionResponse])
async def list_credit_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    user_id: Optional[int] = None,
    transaction_type: Optional[TransactionType] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """积分交易列表（管理员）"""
    query = db.query(CreditTransaction)
    
    if user_id:
        query = query.filter(CreditTransaction.user_id == user_id)
    if transaction_type:
        query = query.filter(CreditTransaction.transaction_type == transaction_type)
    if start_date:
        query = query.filter(CreditTransaction.created_at >= start_date)
    if end_date:
        query = query.filter(CreditTransaction.created_at <= end_date)
    
    transactions = query.order_by(CreditTransaction.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return [
        CreditTransactionResponse(
            id=t.id,
            transaction_type=t.transaction_type,
            credit_type=t.credit_type,
            amount_usd=t.amount_usd,
            credits=t.credits,
            transfer_receipt=t.transfer_receipt,
            remark=t.remark,
            expires_at=t.expires_at,
            created_at=t.created_at,
        )
        for t in transactions
    ]


@router.post("/models", response_model=ModelConfigResponse, status_code=status.HTTP_201_CREATED)
async def create_model(
    model_data: ModelConfigCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """创建模型配置"""
    model = ModelConfig(**model_data.dict())
    db.add(model)
    db.commit()
    db.refresh(model)
    
    # 记录审计日志
    audit_log = AuditLog(
        action=AuditAction.PRICING_CREATE,
        target=f"{model.model_name}/{model.model_version or 'default'}",
        remark="初始价格配置",
        operator_id=admin.id,
        operator_email=admin.email,
    )
    db.add(audit_log)
    db.commit()
    
    return model


@router.get("/models", response_model=List[ModelConfigResponse])
async def list_models_admin(
    status: Optional[ModelStatus] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """模型列表（管理员，包含所有状态）"""
    query = db.query(ModelConfig)
    
    if status:
        query = query.filter(ModelConfig.status == status)
    
    models = query.all()
    return models


@router.patch("/models/{model_id}", response_model=ModelConfigResponse)
async def update_model(
    model_id: int,
    model_data: ModelConfigUpdate,
    remark: str = Query(..., description="备注（必填）"),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """更新模型配置"""
    model = db.query(ModelConfig).filter(ModelConfig.id == model_id).first()
    if not model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模型不存在",
        )
    
    # 更新字段
    update_data = model_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(model, key, value)
    
    model.updated_at = datetime.utcnow()
    
    # 如果价格有变更，创建新版本
    if any(key in update_data for key in ["pricing_config", "original_price_usd", "sale_price_usd", "discount"]):
        model.version += 1
        model.effective_from = datetime.utcnow()
    
    db.commit()
    db.refresh(model)
    
    # 记录审计日志
    audit_log = AuditLog(
        action=AuditAction.PRICING_UPDATE,
        target=f"{model.model_name}/{model.model_version or 'default'}",
        remark=remark,
        operator_id=admin.id,
        operator_email=admin.email,
    )
    db.add(audit_log)
    db.commit()
    
    return model


@router.get("/audit-logs", response_model=List[AuditLogResponse])
async def list_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    action: Optional[AuditAction] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """操作审计日志"""
    query = db.query(AuditLog)
    
    if action:
        query = query.filter(AuditLog.action == action)
    if start_date:
        query = query.filter(AuditLog.created_at >= start_date)
    if end_date:
        query = query.filter(AuditLog.created_at <= end_date)
    
    logs = query.order_by(AuditLog.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return [
        AuditLogResponse(
            id=log.id,
            action=log.action,
            target=log.target,
            remark=log.remark,
            operator_id=log.operator_id,
            operator_email=log.operator_email,
            ip_address=log.ip_address,
            user_agent=log.user_agent,
            created_at=log.created_at,
        )
        for log in logs
    ]

