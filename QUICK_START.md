# 快速启动指南

## 前置要求

1. **Python 3.8+** 
   - 检查: `python --version` 或 `python3 --version`
   - 下载: https://www.python.org/downloads/

2. **PostgreSQL数据库** (可选，开发环境可使用SQLite)
   - 下载: https://www.postgresql.org/download/

## 快速启动步骤

### Windows

1. **打开终端，进入backend目录**
   ```cmd
   cd backend
   ```

2. **安装依赖**
   ```cmd
   pip install -r requirements.txt
   ```

3. **配置环境变量** (可选)
   ```cmd
   copy .env.example .env
   ```
   编辑 `.env` 文件，配置数据库连接等

4. **初始化数据库** (如果使用PostgreSQL)
   ```cmd
   python init_db.py
   ```
   或使用Alembic:
   ```cmd
   alembic revision --autogenerate -m "Initial migration"
   alembic upgrade head
   ```

5. **启动服务**
   ```cmd
   python run.py
   ```
   或直接运行:
   ```cmd
   start.bat
   ```

6. **访问API文档**
   - Swagger UI: http://localhost:8000/api/docs
   - ReDoc: http://localhost:8000/api/redoc
   - 健康检查: http://localhost:8000/health

### Linux/Mac

1. **打开终端，进入backend目录**
   ```bash
   cd backend
   ```

2. **安装依赖**
   ```bash
   pip3 install -r requirements.txt
   ```

3. **配置环境变量** (可选)
   ```bash
   cp .env.example .env
   ```
   编辑 `.env` 文件

4. **初始化数据库**
   ```bash
   python3 init_db.py
   ```
   或使用Alembic:
   ```bash
   alembic revision --autogenerate -m "Initial migration"
   alembic upgrade head
   ```

5. **启动服务**
   ```bash
   chmod +x start.sh
   ./start.sh
   ```
   或直接运行:
   ```bash
   python3 run.py
   ```

## 使用SQLite进行开发测试

如果暂时没有PostgreSQL，可以修改配置使用SQLite：

1. **修改 `backend/app/core/config.py`**:
   ```python
   DATABASE_URL: str = "sqlite:///./developer_platform.db"
   ```

2. **修改 `backend/app/core/database.py`**:
   ```python
   engine = create_engine(
       settings.DATABASE_URL,
       connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
       pool_pre_ping=True,
   )
   ```

3. **初始化数据库**
   ```bash
   python init_db.py
   ```

## 常见问题

### 1. 端口被占用

如果8000端口被占用，可以修改 `run.py`:
```python
uvicorn.run(
    "app.main:app",
    host="0.0.0.0",
    port=8001,  # 修改端口
    reload=True,
)
```

### 2. 数据库连接失败

- 检查PostgreSQL服务是否启动
- 检查 `.env` 文件中的 `DATABASE_URL` 配置
- 确认数据库用户权限

### 3. 依赖安装失败

- 使用国内镜像源:
  ```bash
  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```

### 4. 模块导入错误

确保在 `backend` 目录下运行，或设置PYTHONPATH:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

## 测试API

服务启动后，可以使用以下方式测试：

### 1. 使用curl

```bash
# 健康检查
curl http://localhost:8000/health

# 获取模型列表
curl http://localhost:8000/api/v1/models
```

### 2. 使用浏览器

访问 http://localhost:8000/api/docs 查看交互式API文档

### 3. 使用Postman

导入API文档，或手动创建请求测试

## 下一步

1. **创建测试用户**: 通过 `/api/v1/auth/register` 注册
2. **创建API密钥**: 登录后通过 `/api/v1/api-keys` 创建
3. **测试API调用**: 使用API密钥调用作业创建接口

## 开发模式

服务默认运行在开发模式（`reload=True`），代码修改后会自动重载。

生产环境请使用:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

