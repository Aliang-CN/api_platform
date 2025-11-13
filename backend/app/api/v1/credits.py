"""
积分相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.user import User
from app.models.credit_transaction import CreditTransaction, TransactionType, CreditType
from app.api.v1.auth import get_current_user
from app.schemas.credit import CreditBalance, CreditTransactionResponse
from app.core.config import settings
from decimal import Decimal

router = APIRouter()


@router.get("/balance", response_model=CreditBalance)
async def get_credit_balance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """查询积分余额"""
    # 计算测试积分余额（未过期）
    now = datetime.utcnow()
    test_credits_query = db.query(func.sum(CreditTransaction.credits)).filter(
        CreditTransaction.user_id == current_user.id,
        CreditTransaction.credit_type == CreditType.TEST
    )
    # 只计算未过期的测试积分
    test_credits_query = test_credits_query.filter(
        (CreditTransaction.expires_at.is_(None)) | (CreditTransaction.expires_at > now)
    )
    test_credits = test_credits_query.scalar() or Decimal("0")
    
    # 计算正式积分余额
    formal_credits = db.query(func.sum(CreditTransaction.credits)).filter(
        CreditTransaction.user_id == current_user.id,
        CreditTransaction.credit_type == CreditType.FORMAL
    ).scalar() or Decimal("0")
    
    total_credits = test_credits + formal_credits
    
    # 检查是否有即将过期的测试积分
    test_expires_at = db.query(func.min(CreditTransaction.expires_at)).filter(
        CreditTransaction.user_id == current_user.id,
        CreditTransaction.credit_type == CreditType.TEST,
        CreditTransaction.expires_at > datetime.utcnow()
    ).scalar()
    
    # 低余额提醒
    low_balance_warning = total_credits < settings.LOW_BALANCE_THRESHOLD
    
    return CreditBalance(
        total_credits=total_credits,
        test_credits=test_credits,
        formal_credits=formal_credits,
        test_credits_expires_at=test_expires_at,
        low_balance_warning=low_balance_warning,
    )


@router.get("/transactions", response_model=List[CreditTransactionResponse])
async def get_credit_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """查询积分交易记录（最近N天）"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    transactions = db.query(CreditTransaction).filter(
        CreditTransaction.user_id == current_user.id,
        CreditTransaction.created_at >= start_date
    ).order_by(CreditTransaction.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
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

