"""
安全相关工具函数
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings
import secrets
import uuid

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """生成密码哈希"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建JWT访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """解码JWT令牌"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None


def generate_api_key() -> str:
    """生成API Key（格式：sk-xxxxx）"""
    random_part = secrets.token_urlsafe(32)[:32]
    return f"sk-{random_part}"


def generate_user_uuid() -> str:
    """生成用户UUID（格式：usr_xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx）"""
    return f"usr_{uuid.uuid4()}"


def generate_job_id(model_name: str, model_type: str, resolution: str, duration: Optional[int] = None) -> str:
    """生成作业ID"""
    random_str = secrets.token_urlsafe(9)[:9]
    if duration:
        # 视频模型：{模型名}_{类型}_{分辨率}_{时长}_{随机串}
        return f"{model_name.lower().replace(' ', '')}_{model_type}_{resolution}_{duration}s_{random_str}"
    else:
        # 图片模型：{模型名}_{类型}_{分辨率}_{随机串}
        return f"{model_name.lower().replace(' ', '')}_{model_type}_{resolution}_{random_str}"


def mask_api_key(api_key: str) -> str:
    """脱敏API Key（显示前7位+后4位）"""
    if len(api_key) <= 11:
        return "*" * len(api_key)
    return f"{api_key[:7]}...{api_key[-4:]}"


def hash_api_key(api_key: str) -> str:
    """对API Key进行哈希"""
    import hashlib
    return hashlib.sha256(api_key.encode()).hexdigest()

