"""
API v1 路由
"""
from fastapi import APIRouter
from app.api.v1 import auth, api_keys, jobs, credits, models, admin

api_router = APIRouter()

# 注册子路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(api_keys.router, prefix="/api-keys", tags=["API密钥"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["作业"])
api_router.include_router(credits.router, prefix="/credits", tags=["积分"])
api_router.include_router(models.router, prefix="/models", tags=["模型"])
api_router.include_router(admin.router, prefix="/admin", tags=["管理后台"])

