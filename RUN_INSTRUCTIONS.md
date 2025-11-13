# 运行说明

## 当前状态

代码已经完成并通过验证，可以运行。如果遇到问题，请按照以下步骤操作。

## 运行步骤

### 方法1: 使用启动脚本（推荐）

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

### 方法2: 手动运行

1. **打开终端/命令行**

2. **进入backend目录**
   ```bash
   cd backend
   ```

3. **检查Python环境**
   ```bash
   python --version
   # 或
   python3 --version
   ```
   需要Python 3.8或更高版本

4. **安装依赖**（如果未安装）
   ```bash
   pip install -r requirements.txt
   # 或使用国内镜像
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

5. **配置数据库**（可选，开发环境可使用SQLite）

   如果使用PostgreSQL，需要：
   - 创建数据库
   - 配置 `.env` 文件中的 `DATABASE_URL`

   如果使用SQLite（快速测试），修改 `backend/app/core/config.py`:
   ```python
   DATABASE_URL: str = "sqlite:///./developer_platform.db"
   ```
   
   并修改 `backend/app/core/database.py`:
   ```python
   engine = create_engine(
       settings.DATABASE_URL,
       connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
       pool_pre_ping=True,
   )
   ```

6. **初始化数据库**
   ```bash
   python init_db.py
   ```

7. **启动服务**
   ```bash
   python run.py
   ```

   或使用uvicorn直接启动:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

8. **访问服务**
   - API文档: http://localhost:8000/api/docs
   - ReDoc文档: http://localhost:8000/api/redoc
   - 健康检查: http://localhost:8000/health

## 验证服务运行

### 1. 检查健康状态
```bash
curl http://localhost:8000/health
```

预期响应:
```json
{"status": "healthy"}
```

### 2. 访问API文档
在浏览器中打开: http://localhost:8000/api/docs

### 3. 测试API端点
```bash
# 获取模型列表
curl http://localhost:8000/api/v1/models

# 根路径
curl http://localhost:8000/
```

## 常见问题排查

### 问题1: Python未找到

**症状**: `python: command not found` 或 `'python' 不是内部或外部命令`

**解决方案**:
- Windows: 从 https://www.python.org/downloads/ 安装Python，安装时勾选"Add Python to PATH"
- Linux: `sudo apt install python3 python3-pip` (Ubuntu/Debian) 或 `sudo yum install python3 python3-pip` (CentOS/RHEL)
- Mac: `brew install python3`

### 问题2: 依赖安装失败

**症状**: `pip install` 报错

**解决方案**:
```bash
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题3: 数据库连接失败

**症状**: `sqlalchemy.exc.OperationalError` 或连接超时

**解决方案**:
- 检查PostgreSQL服务是否运行
- 检查数据库连接字符串是否正确
- 使用SQLite进行快速测试（见方法2步骤5）

### 问题4: 端口被占用

**症状**: `Address already in use` 或 `端口已被占用`

**解决方案**:
- 修改 `run.py` 中的端口号:
  ```python
  uvicorn.run(
      "app.main:app",
      host="0.0.0.0",
      port=8001,  # 改为其他端口
      reload=True,
  )
  ```

### 问题5: 模块导入错误

**症状**: `ModuleNotFoundError` 或 `ImportError`

**解决方案**:
- 确保在 `backend` 目录下运行
- 检查 `PYTHONPATH` 环境变量
- 使用虚拟环境:
  ```bash
  python -m venv venv
  # Windows
  venv\Scripts\activate
  # Linux/Mac
  source venv/bin/activate
  pip install -r requirements.txt
  ```

## 开发模式 vs 生产模式

### 开发模式（当前配置）
- 自动重载: 代码修改后自动重启
- 详细日志: 显示请求和错误详情
- 调试模式: 显示堆栈跟踪

启动命令:
```bash
python run.py
```

### 生产模式
- 多进程: 使用多个worker
- 性能优化: 关闭调试和自动重载
- 日志管理: 使用生产级日志配置

启动命令:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 下一步操作

服务启动成功后：

1. **访问API文档**: http://localhost:8000/api/docs
2. **测试注册接口**: 创建测试用户
3. **创建API密钥**: 用于API调用
4. **测试作业创建**: 验证完整流程

## 需要帮助？

如果遇到其他问题：
1. 查看 `QUICK_START.md` 获取详细步骤
2. 检查 `CODE_VALIDATION_REPORT.md` 了解代码状态
3. 查看终端错误信息进行排查

