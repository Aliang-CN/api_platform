"""
作业相关Schema
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal
from app.models.job import JobStatus


class JobCreate(BaseModel):
    """创建作业"""
    model_name: str
    model_type: str  # video/image
    model_spec: Optional[str] = None  # normal/fast等
    resolution: Optional[str] = None  # 720p/1080p/4K等
    prompt: Optional[str] = None
    duration: Optional[int] = None  # 预计时长（秒）
    images_count: Optional[int] = None  # 图片数量
    task_uuid: Optional[str] = None  # 客户端任务UUID


class JobUsage(BaseModel):
    """作业用量"""
    seconds: Optional[int] = None
    images: Optional[int] = None


class JobResponse(BaseModel):
    """作业响应"""
    id: int
    job_id: str
    task_uuid: Optional[str] = None
    model_name: str
    model_type: str
    model_spec: Optional[str] = None
    resolution: Optional[str] = None
    status: JobStatus
    result_url: Optional[str] = None
    error_message: Optional[str] = None
    error_code: Optional[str] = None
    usage: Optional[JobUsage] = None
    charge_credits: Decimal
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    """作业列表响应"""
    total: int
    page: int
    page_size: int
    items: list[JobResponse]

