def file_lines():
    # requirements.txt
    lines = """# Web框架
fastapi==0.104.1
uvicorn[standard]==0.24.0
websockets==12.0

# 数据库
tortoise-orm

# MT5连接
MetaTrader5==5.0.44

# 数据处理
pandas==2.1.3
numpy==1.24.3
pydantic==2.5.0
pydantic-settings==2.1.0

# 量化分析
ta-lib==0.4.28  # 技术分析库

# 工具类
python-dotenv==1.0.0
python-multipart==0.0.6
aiofiles==23.2.1
redis==5.0.1  # 用于缓存和消息队列

# 安全
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.1.2

# 日志
loguru==0.7.2

# 测试
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.1
"""
    return lines, "requirements.txt"
