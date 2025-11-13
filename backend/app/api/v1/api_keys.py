"""
API密钥管理API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import generate_api_key, mask_api_key, hash_api_key
from app.models.api_key import APIKey
from app.models.user import User
from app.api.v1.auth import get_current_user
from app.schemas.api_key import APIKeyCreate, APIKeyResponse, APIKeyCreateResponse, APIKeyUpdate
from datetime import datetime

router = APIRouter()


@router.post("", response_model=APIKeyCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    api_key_data: APIKeyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建API密钥"""
    # 生成API Key
    api_key = generate_api_key()
    key_hash = hash_api_key(api_key)
    key_prefix = api_key[:7]
    
    # 保存到数据库
    db_api_key = APIKey(
        user_id=current_user.id,
        key_hash=key_hash,
        key_prefix=key_prefix,
        is_active=True,
    )
    db.add(db_api_key)
    db.commit()
    db.refresh(db_api_key)
    
    return APIKeyCreateResponse(
        id=db_api_key.id,
        api_key=api_key,  # 仅此一次可见
        key_prefix=key_prefix,
        created_at=db_api_key.created_at,
    )


@router.get("", response_model=List[APIKeyResponse])
async def list_api_keys(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取API密钥列表"""
    api_keys = db.query(APIKey).filter(APIKey.user_id == current_user.id).all()
    return [
        APIKeyResponse(
            id=key.id,
            key_prefix=mask_api_key(f"{key.key_prefix}..."),
            is_active=key.is_active,
            created_at=key.created_at,
            last_used_at=key.last_used_at,
        )
        for key in api_keys
    ]


@router.patch("/{key_id}", response_model=APIKeyResponse)
async def update_api_key(
    key_id: int,
    api_key_data: APIKeyUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新API密钥（启用/禁用）"""
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API密钥不存在",
        )
    
    if api_key_data.is_active is not None:
        api_key.is_active = api_key_data.is_active
    
    db.commit()
    db.refresh(api_key)
    
    return APIKeyResponse(
        id=api_key.id,
        key_prefix=mask_api_key(f"{api_key.key_prefix}..."),
        is_active=api_key.is_active,
        created_at=api_key.created_at,
        last_used_at=api_key.last_used_at,
    )


@router.post("/{key_id}/reset", response_model=APIKeyCreateResponse)
async def reset_api_key(
    key_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """重置API密钥（生成新的）"""
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API密钥不存在",
        )
    
    # 生成新密钥
    new_api_key = generate_api_key()
    api_key.key_hash = hash_api_key(new_api_key)
    api_key.key_prefix = new_api_key[:7]
    api_key.is_active = True
    
    db.commit()
    db.refresh(api_key)
    
    return APIKeyCreateResponse(
        id=api_key.id,
        api_key=new_api_key,  # 仅此一次可见
        key_prefix=api_key.key_prefix,
        created_at=api_key.created_at,
    )


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_api_key(
    key_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除API密钥"""
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API密钥不存在",
        )
    
    db.delete(api_key)
    db.commit()
    
    return None

