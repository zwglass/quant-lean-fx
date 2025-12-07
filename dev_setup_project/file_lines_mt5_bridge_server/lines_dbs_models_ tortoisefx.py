def file_lines():
    # dbs/models/tortoise_fx.py - EA连接管理 文件行
    lines = """from tortoise.models import Model
from tortoise import fields
from typing import ClassVar  # 类变量

class FxTick(Model):
    \"\"\"
    外汇交易Tick数据模型
    \"\"\"
    id = fields.IntField(pk=True)  # 主键
    # 交易品种，例如 EUR/USD
    symbol = fields.CharField(max_length=20, index=True)
    # 时间戳 (通常精确到毫秒)
    timestamp = fields.DatetimeField(index=True)
    # 买价
    bid = fields.DecimalField(max_digits=10, decimal_places=5)
    # 卖价
    ask = fields.DecimalField(max_digits=10, decimal_places=5)
    # 成交量（可选）
    volume = fields.FloatField(null=True)
    # 数据来源（可选）
    source = fields.CharField(max_length=50, null=True)

    class Meta:
        table = "fx_ticks"  # 自定义表名
        # 创建复合索引，便于按品种和时间范围快速查询
        indexes: ClassVar = [("symbol", "timestamp")]
"""

    return lines, "dbs/models/tortoise_fx.py"
