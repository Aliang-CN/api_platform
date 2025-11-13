"""
积分相关Schema
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal
from app.models.credit_transaction import TransactionType, CreditType


class CreditBalance(BaseModel):
    """积分余额"""
    total_credits: Decimal
    test_credits: Decimal
    formal_credits: Decimal
    test_credits_expires_at: Optional[datetime] = None
    low_balance_warning: bool = False


class CreditTransactionResponse(BaseModel):
    """积分交易响应"""
    id: int
    transaction_type: TransactionType
    credit_type: CreditType
    amount_usd: Optional[Decimal] = None
    credits: Decimal
    transfer_receipt: Optional[str] = None
    remark: Optional[str] = None
    expires_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

