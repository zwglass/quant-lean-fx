def file_lines():
    # dbs/db_init_handle.py - 初始化数据库 文件行
    lines = """from tortoise import Tortoise, run_async

async def init_db():
    # 以SQLite为例，也可替换为MySQL或PostgreSQL连接字符串
    db_url = "sqlite://db.sqlite3"  
    await Tortoise.init(
        db_url=db_url,
        modules={"models": ["__main__"]}  # 指向定义模型的模块
    )
    # 生成数据库表（仅在开发环境使用，生产环境请使用迁移工具Aerich）
    await Tortoise.generate_schemas()  
    print("数据库和表已初始化完成！")

# 运行异步初始化
if __name__ == "__main__":
    run_async(init_db())
"""

    return lines, 'dbs/db_init_handle.py'