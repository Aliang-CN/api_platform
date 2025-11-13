"""
作业模型
"""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Enum as SQLEnum, JSON, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class JobStatus(str, enum.Enum):
    """作业状态"""
    QUEUED = "queued"      # 排队中
    RUNNING = "running"    # 执行中
    SUCCEEDED = "succeeded"  # 成功
    FAILED = "failed"      # 失败


class Job(Base):
    """作业表"""
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True, nullable=False)  # 作业ID
    task_uuid = Column(String, index=True, nullable=True)  # 客户端传入的任务UUID
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    api_key_id = Column(Integer, ForeignKey("api_keys.id"), nullable=True)
    
    # 模型信息
    model_name = Column(String, nullable=False)
    model_type = Column(String, nullable=False)  # video/image
    model_spec = Column(String, nullable=True)  # normal/fast等
    resolution = Column(String, nullable=True)  # 720p/1080p/4K等
    
    # 作业参数
    prompt = Column(String, nullable=True)
    duration = Column(Integer, nullable=True)  # 时长（秒）
    expected_duration = Column(Integer, nullable=True)  # 预计时长（秒）
    images_count = Column(Integer, nullable=True)  # 图片数量
    
    # 状态和结果
    status = Column(SQLEnum(JobStatus), default=JobStatus.QUEUED, nullable=False)
    result_url = Column(String, nullable=True)  # 结果URL
    error_message = Column(String, nullable=True)  # 错误信息
    error_code = Column(String, nullable=True)  # 错误码
    
    # 计费信息
    charge_credits = Column(Numeric(10, 2), default=0, nullable=False)  # 实际扣费积分
    pre_charge_credits = Column(Numeric(10, 2), default=0, nullable=False)  # 预扣积分
    refund_credits = Column(Numeric(10, 2), default=0, nullable=False)  # 退回积分
    usage_seconds = Column(Integer, nullable=True)  # 实际使用秒数
    usage_images = Column(Integer, nullable=True)  # 实际使用图片数
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # 关联关系
    user = relationship("User", back_populates="jobs")
    api_key = relationship("APIKey", back_populates="jobs")

