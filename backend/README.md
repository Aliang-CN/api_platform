# 后端服务

基于 FastAPI 的开发者平台后端服务。

## 技术栈

- **框架**: FastAPI
- **数据库**: PostgreSQL
- **ORM**: SQLAlchemy
- **迁移工具**: Alembic
- **认证**: JWT + API Key

## 项目结构

```
backend/
├── app/
│   ├── api/           # API路由
│   │   └── v1/        # v1版本API
│   ├── core/          # 核心配置
│   ├── models/        # 数据库模型
│   ├── schemas/       # Pydantic模式
│   ├── services/      # 业务逻辑
│   └── main.py        # 应用入口
├── alembic/           # 数据库迁移
└── requirements.txt   # 依赖包
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

主要配置项：
- `DATABASE_URL`: 数据库连接字符串
- `SECRET_KEY`: JWT密钥（生产环境请使用强随机字符串）
- `CORS_ORIGINS`: 允许的跨域来源

### 3. 初始化数据库

**方式1：使用Alembic（推荐）**

```bash
# 创建迁移文件
alembic revision --autogenerate -m "Initial migration"

# 执行迁移
alembic upgrade head
```

**方式2：直接创建表**

```bash
python init_db.py
```

### 4. 启动服务

**开发环境**:

```bash
python run.py
# 或
uvicorn app.main:app --reload
```

**生产环境**:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

服务启动后：
- API文档: http://localhost:8000/api/docs
- ReDoc文档: http://localhost:8000/api/redoc

## API端点

### 认证相关
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `GET /api/v1/auth/me` - 获取当前用户信息

### API密钥管理
- `POST /api/v1/api-keys` - 创建API密钥
- `GET /api/v1/api-keys` - 获取API密钥列表
- `PATCH /api/v1/api-keys/{key_id}` - 更新API密钥
- `POST /api/v1/api-keys/{key_id}/reset` - 重置API密钥
- `DELETE /api/v1/api-keys/{key_id}` - 删除API密钥

### 作业管理
- `POST /api/v1/jobs` - 创建作业
- `GET /api/v1/jobs/{job_id}` - 查询作业状态
- `GET /api/v1/jobs` - 作业列表

### 积分管理
- `GET /api/v1/credits/balance` - 查询积分余额
- `GET /api/v1/credits/transactions` - 查询积分交易记录

### 模型管理
- `GET /api/v1/models` - 获取可用模型列表

### 管理后台
- `GET /api/v1/admin/dashboard/stats` - Dashboard统计
- `GET /api/v1/admin/users` - 用户列表
- `PATCH /api/v1/admin/users/{user_id}` - 更新用户
- `POST /api/v1/admin/credits/recharge` - 单用户充值
- `POST /api/v1/admin/credits/recharge/batch` - 批量充值
- `POST /api/v1/admin/credits/gift` - 赠送测试积分
- `POST /api/v1/admin/models` - 创建模型配置
- `GET /api/v1/admin/models` - 模型列表（管理员）
- `PATCH /api/v1/admin/models/{model_id}` - 更新模型配置
- `GET /api/v1/admin/audit-logs` - 操作审计日志

## 数据库模型

- **User**: 用户表
- **APIKey**: API密钥表
- **Job**: 作业表
- **CreditTransaction**: 积分交易表
- **ModelConfig**: 模型配置表
- **PricingConfig**: 价格配置历史表
- **AuditLog**: 操作审计表

## 开发规范

1. **代码风格**: 遵循PEP 8
2. **类型提示**: 使用类型注解
3. **文档字符串**: 所有函数和类都需要文档字符串
4. **错误处理**: 使用HTTPException返回标准错误响应
5. **数据库操作**: 使用SQLAlchemy ORM，避免原生SQL

## 测试

```bash
# 运行测试（待实现）
pytest
```

## 部署

### Docker部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 环境变量

生产环境必须配置：
- `DATABASE_URL`: 生产数据库连接
- `SECRET_KEY`: 强随机密钥
- `CORS_ORIGINS`: 允许的前端域名

## 注意事项

1. **API Key安全**: API Key创建后仅展示一次，请妥善保管
2. **密码安全**: 使用bcrypt哈希存储密码
3. **JWT过期**: 默认7天，可在配置中修改
4. **数据库迁移**: 使用Alembic管理数据库版本
5. **审计日志**: 所有关键操作都会记录审计日志

