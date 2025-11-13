"""
审计相关Schema
"""
from pydantic import BaseModel
from datetime import datetime
from app.models.audit_log import AuditAction


class AuditLogResponse(BaseModel):
    """审计日志响应"""
    id: int
    action: AuditAction
    target: str
    remark: str
    operator_id: int
    operator_email: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

