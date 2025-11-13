# 开发者平台 MVP

基于 PRD 文档实现的最小可用版本（MVP）开发者平台系统。

## 项目结构

```
.
├── backend/              # 后端API服务（FastAPI）
│   ├── app/
│   │   ├── api/         # API路由
│   │   ├── core/        # 核心配置
│   │   ├── models/      # 数据库模型
│   │   ├── schemas/     # Pydantic模式
│   │   ├── services/    # 业务逻辑
│   │   └── utils/       # 工具函数
│   ├── alembic/         # 数据库迁移
│   └── requirements.txt
├── frontend/            # 前端应用（React + TypeScript）
│   ├── developer/       # 开发者平台
│   ├── admin/           # 管理后台
│   └── shared/          # 共享组件
└── docs/                # 文档
```

## 核心功能

### 开发者平台
- 登录/注册/找回密码
- API密钥管理
- 用量查询与导出
- 积分余额查询
- 作业列表与状态查询
- API文档与示例

### 管理后台
- 用户管理
- 积分管理（充值、流水）
- 大模型管理（价格配置、上下架）
- 操作审计

## 技术栈

- 后端：FastAPI + SQLAlchemy + PostgreSQL
- 前端：React + TypeScript + Vite
- 认证：JWT + API Key
- 文档：OpenAPI/Swagger

## 快速开始

### 后端

**Windows:**
```cmd
cd backend
start.bat
```

**Linux/Mac:**
```bash
cd backend
chmod +x start.sh
./start.sh
```

**手动启动:**
```bash
cd backend
pip install -r requirements.txt
python init_db.py  # 初始化数据库（首次运行）
python run.py      # 启动服务
```

服务启动后访问：
- API文档: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc
- 健康检查: http://localhost:8000/health

详细说明请查看 [RUN_INSTRUCTIONS.md](RUN_INSTRUCTIONS.md) 或 [QUICK_START.md](QUICK_START.md)

### 前端
```bash
cd frontend
npm install
npm run dev
```

## 开发规范

- API采用RESTful风格
- 统一错误处理和响应格式
- 所有敏感操作记录审计日志
- 支持多语言（中英文）

