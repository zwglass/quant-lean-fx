def file_lines():
    # dbs/database_manager.py - 数据库连接管理类 文件行
    lines = """# database.py
from tortoise import Tortoise
from contextlib import asynccontextmanager
from fastapi import FastAPI

class DatabaseManager:
    \"\"\"专门为FastAPI调整的数据库管理器\"\"\"
    
    @staticmethod
    async def init_db(db_url: str = "sqlite://db.sqlite3"):
        \"\"\"
        初始化数据库连接（适合在FastAPI启动时调用）
        \"\"\"
        await Tortoise.init(
            db_url=db_url,
            modules={"models": ["models"]}  # 指向你的模型文件
        )
        await Tortoise.generate_schemas()
        print("数据库连接已建立")
    
    @staticmethod
    async def close_db():
        \"\"\"关闭数据库连接（适合在FastAPI关闭时调用）\"\"\"
        await Tortoise.close_connections()
        print("数据库连接已关闭")

# FastAPI生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    \"\"\"管理FastAPI应用的启动和关闭事件\"\"\"
    # 启动时初始化数据库
    await DatabaseManager.init_db("sqlite://fastapi.db")
    yield
    # 关闭时清理连接
    await DatabaseManager.close_db()
"""

    return lines, 'dbs/database_manager.py'