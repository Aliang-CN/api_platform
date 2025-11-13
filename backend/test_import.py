"""
测试导入，检查依赖是否正确安装
"""
import sys

print("Python版本:", sys.version)
print("\n正在检查依赖包...")

try:
    import fastapi
    print("✓ FastAPI")
except ImportError as e:
    print("✗ FastAPI -", e)

try:
    import uvicorn
    print("✓ Uvicorn")
except ImportError as e:
    print("✗ Uvicorn -", e)

try:
    import sqlalchemy
    print("✓ SQLAlchemy")
except ImportError as e:
    print("✗ SQLAlchemy -", e)

try:
    import pydantic
    print("✓ Pydantic")
except ImportError as e:
    print("✗ Pydantic -", e)

try:
    from app.main import app
    print("✓ 应用导入成功")
except Exception as e:
    print("✗ 应用导入失败 -", e)

print("\n检查完成！")

