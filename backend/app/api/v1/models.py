"""
模型相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.model_config import ModelConfig, ModelStatus
from app.schemas.model import ModelConfigResponse

router = APIRouter()


@router.get("", response_model=List[ModelConfigResponse])
async def list_models(
    model_type: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取模型列表（仅上架模型）"""
    query = db.query(ModelConfig).filter(ModelConfig.status == ModelStatus.ONLINE)
    
    if model_type:
        query = query.filter(ModelConfig.model_type == model_type)
    
    models = query.all()
    
    return [
        ModelConfigResponse(
            id=m.id,
            model_name=m.model_name,
            model_version=m.model_version,
            model_type=m.model_type,
            description_zh=m.description_zh,
            description_en=m.description_en,
            pricing_config=m.pricing_config,
            original_price_usd=m.original_price_usd,
            sale_price_usd=m.sale_price_usd,
            discount=m.discount,
            billing_unit=m.billing_unit,
            min_billing_unit=m.min_billing_unit,
            rounding_method=m.rounding_method,
            capabilities=m.capabilities,
            source_channel_id=m.source_channel_id,
            status=m.status,
            version=m.version,
            effective_from=m.effective_from,
            created_at=m.created_at,
            updated_at=m.updated_at,
        )
        for m in models
    ]

