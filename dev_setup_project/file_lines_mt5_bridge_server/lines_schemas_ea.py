def file_lines():
    # schemas/ea.py  通信数据模型文件 行
    lines = """from pydantic import BaseModel, Field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum

class TimeFrame(str, Enum):
    \"\"\"时间帧枚举\"\"\"
    M1 = "M1"
    M5 = "M5"
    M15 = "M15"
    M30 = "M30"
    H1 = "H1"
    H4 = "H4"
    D1 = "D1"
    W1 = "W1"
    MN1 = "MN1"

class TickData(BaseModel):
    \"\"\"Tick数据模型\"\"\"
    symbol: str
    time: datetime
    bid: float
    ask: float
    last: float
    volume: int
    spread: float
    
class EARequest(BaseModel):
    \"\"\"EA请求模型\"\"\"
    request_id: str = Field(..., description="请求ID")
    ea_id: str = Field(..., description="EA实例ID")
    account_id: int = Field(..., description="MT5账户ID")
    action: str = Field(..., description="请求动作")
    symbol: Optional[str] = Field(None, description="交易品种")
    timeframe: Optional[TimeFrame] = Field(None, description="时间帧")
    tick_count: Optional[int] = Field(1000, description="请求的Tick数量")
    tick_data: Optional[List[TickData]] = Field(None, description="Tick数据")
    timestamp: datetime = Field(default_factory=datetime.now)

class EAResponse(BaseModel):
    \"\"\"EA响应模型\"\"\"
    request_id: str = Field(..., description="对应的请求ID")
    ea_id: str = Field(..., description="EA实例ID")
    action: str = Field(..., description="响应动作")
    success: bool = Field(..., description="是否成功")
    data: Optional[Dict[str, Any]] = Field(None, description="响应数据")
    error: Optional[str] = Field(None, description="错误信息")
    timestamp: datetime = Field(default_factory=datetime.now)

class TradingSignal(BaseModel):
    \"\"\"交易信号模型\"\"\"
    symbol: str
    action: str = Field(..., description="交易动作: BUY, SELL, CLOSE, MODIFY")
    order_type: Optional[str] = Field(None, description="订单类型")
    volume: Optional[float] = Field(None, description="交易量")
    price: Optional[float] = Field(None, description="价格")
    stop_loss: Optional[float] = Field(None, description="止损")
    take_profit: Optional[float] = Field(None, description="止盈")
    magic_number: Optional[int] = Field(234000, description="魔术码")
    comment: Optional[str] = Field("", description="注释")
    expiration: Optional[datetime] = Field(None, description="过期时间")
"""

    return lines, 'schemas/ea.py'
