def file_lines():
    # quant/signal_generator.py - 信号生成器
    lines = """import pandas as pd
import numpy as np
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.schemas.ea import TickData, TimeFrame
from app.quant.strategies.moving_average_crossover import MovingAverageCrossover
from app.quant.strategies.rsi_strategy import RSIStrategy
from app.utils.logger import get_logger

logger = get_logger(__name__)

class SignalGenerator:
    \"\"\"交易信号生成器\"\"\"
    
    def __init__(self):
        self.strategies = {
            "moving_average_crossover": MovingAverageCrossover(),
            "rsi_strategy": RSIStrategy()
        }
    
    async def generate_signal(
        self,
        symbol: str,
        timeframe: TimeFrame,
        tick_data: List[TickData],
        strategy_name: str = "moving_average_crossover"
    ) -> Optional[Dict[str, Any]]:
        \"\"\"生成交易信号\"\"\"
        try:
            # 转换数据为DataFrame
            df = self._convert_to_dataframe(tick_data)
            
            if len(df) < 50:  # 需要足够的数据
                logger.warning(f"数据不足，无法生成信号: {len(df)}条")
                return None
            
            # 选择策略
            strategy = self.strategies.get(strategy_name)
            if not strategy:
                logger.error(f"策略不存在: {strategy_name}")
                return None
            
            # 计算指标
            indicators = strategy.calculate_indicators(df)
            
            # 生成信号
            signal = strategy.generate_signal(df, indicators)
            
            if signal and signal.get("strength", 0) > 0.5:  # 信号强度阈值
                logger.info(f"生成信号: {symbol} {timeframe} {signal}")
                return signal
            
            return None
            
        except Exception as e:
            logger.error(f"生成信号失败: {e}")
            return None
    
    def _convert_to_dataframe(self, tick_data: List[TickData]) -> pd.DataFrame:
        \"\"\"将Tick数据转换为DataFrame\"\"\"
        data = []
        for tick in tick_data:
            data.append({
                'time': tick.time,
                'open': tick.last,
                'high': tick.last,
                'low': tick.last,
                'close': tick.last,
                'volume': tick.volume,
                'bid': tick.bid,
                'ask': tick.ask,
                'spread': tick.spread
            })
        
        df = pd.DataFrame(data)
        if not df.empty:
            df.set_index('time', inplace=True)
        return df
"""
    return lines, 'quant/signal_generator.py'
