"""
作业相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, Header
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from app.core.database import get_db
from app.core.security import generate_job_id, hash_api_key
from app.models.job import Job, JobStatus
from app.models.user import User, UserStatus
from app.models.api_key import APIKey
from app.api.v1.auth import get_current_user
from app.schemas.job import JobCreate, JobResponse, JobListResponse, JobUsage
from decimal import Decimal
import math

router = APIRouter()


def get_user_from_api_key(api_key: str, db: Session) -> Optional[User]:
    """通过API Key获取用户"""
    key_hash = hash_api_key(api_key)
    api_key_obj = db.query(APIKey).filter(
        APIKey.key_hash == key_hash,
        APIKey.is_active == True
    ).first()
    
    if api_key_obj:
        # 更新最后使用时间
        api_key_obj.last_used_at = datetime.utcnow()
        db.commit()
        return api_key_obj.user
    
    return None


def get_current_user_from_api_key(
    authorization: str = Header(..., alias="Authorization"),
    db: Session = Depends(get_db)
) -> User:
    """从API Key获取当前用户（用于API调用）"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证格式",
        )
    
    api_key = authorization[7:]  # 移除 "Bearer " 前缀
    user = get_user_from_api_key(api_key, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的API密钥",
        )
    
    if user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用",
        )
    
    return user


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_data: JobCreate,
    current_user: User = Depends(get_current_user_from_api_key),
    db: Session = Depends(get_db)
):
    """创建作业"""
    # TODO: 获取模型配置和价格
    # TODO: 计算预扣费用
    # TODO: 检查余额
    # TODO: 预扣费用
    
    # 生成作业ID
    job_id = generate_job_id(
        job_data.model_name,
        job_data.model_type or "normal",
        job_data.resolution or "1080p",
        job_data.duration
    )
    
    # 创建作业
    job = Job(
        job_id=job_id,
        task_uuid=job_data.task_uuid,
        user_id=current_user.id,
        model_name=job_data.model_name,
        model_type=job_data.model_type,
        model_spec=job_data.model_spec,
        resolution=job_data.resolution,
        prompt=job_data.prompt,
        duration=job_data.duration,
        expected_duration=job_data.duration,
        images_count=job_data.images_count,
        status=JobStatus.QUEUED,
        pre_charge_credits=Decimal("0"),  # TODO: 计算实际预扣费用
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    return JobResponse(
        id=job.id,
        job_id=job.job_id,
        task_uuid=job.task_uuid,
        model_name=job.model_name,
        model_type=job.model_type,
        model_spec=job.model_spec,
        resolution=job.resolution,
        status=job.status,
        charge_credits=job.charge_credits,
        created_at=job.created_at,
    )


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    current_user: User = Depends(get_current_user_from_api_key),
    db: Session = Depends(get_db)
):
    """查询作业状态"""
    job = db.query(Job).filter(
        Job.job_id == job_id,
        Job.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="作业不存在",
        )
    
    usage = None
    if job.usage_seconds or job.usage_images:
        usage = JobUsage(
            seconds=job.usage_seconds,
            images=job.usage_images,
        )
    
    return JobResponse(
        id=job.id,
        job_id=job.job_id,
        task_uuid=job.task_uuid,
        model_name=job.model_name,
        model_type=job.model_type,
        model_spec=job.model_spec,
        resolution=job.resolution,
        status=job.status,
        result_url=job.result_url,
        error_message=job.error_message,
        error_code=job.error_code,
        usage=usage,
        charge_credits=job.charge_credits,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
    )


@router.get("", response_model=JobListResponse)
async def list_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    model_name: Optional[str] = None,
    status: Optional[JobStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user_from_api_key),
    db: Session = Depends(get_db)
):
    """作业列表"""
    query = db.query(Job).filter(Job.user_id == current_user.id)
    
    if model_name:
        query = query.filter(Job.model_name == model_name)
    if status:
        query = query.filter(Job.status == status)
    if start_date:
        query = query.filter(Job.created_at >= start_date)
    if end_date:
        query = query.filter(Job.created_at <= end_date)
    
    total = query.count()
    jobs = query.order_by(Job.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return JobListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[
            JobResponse(
                id=job.id,
                job_id=job.job_id,
                task_uuid=job.task_uuid,
                model_name=job.model_name,
                model_type=job.model_type,
                model_spec=job.model_spec,
                resolution=job.resolution,
                status=job.status,
                result_url=job.result_url,
                error_message=job.error_message,
                error_code=job.error_code,
                usage=JobUsage(seconds=job.usage_seconds, images=job.usage_images) if (job.usage_seconds or job.usage_images) else None,
                charge_credits=job.charge_credits,
                created_at=job.created_at,
                started_at=job.started_at,
                completed_at=job.completed_at,
            )
            for job in jobs
        ]
    )

