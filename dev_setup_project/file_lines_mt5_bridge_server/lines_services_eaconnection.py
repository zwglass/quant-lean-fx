def file_lines():
    # services/ea_connection.py - EA连接管理 文件行
    lines = """from typing import Dict, Optional
from fastapi import WebSocket
from datetime import datetime
import uuid
from app.utils.logger import get_logger

logger = get_logger(__name__)

class EAConnectionManager:
    \"\"\"EA连接管理器\"\"\"
    
    def __init__(self):
        self.ea_connections: Dict[str, Dict] = {}
        self.ea_sessions: Dict[str, str] = {}  # session_id -> ea_id
    
    async def register_ea(
        self, 
        ea_id: str, 
        account_id: int, 
        websocket: WebSocket
    ):
        \"\"\"注册EA连接\"\"\"
        session_id = str(uuid.uuid4())
        
        self.ea_connections[ea_id] = {
            "session_id": session_id,
            "account_id": account_id,
            "websocket": websocket,
            "registered_at": datetime.now(),
            "last_active": datetime.now(),
            "symbol": None,
            "timeframe": None,
            "status": "active"
        }
        
        self.ea_sessions[session_id] = ea_id
        
        logger.info(f"EA注册成功: {ea_id}, 账户: {account_id}, 会话ID: {session_id}")
    
    async def unregister_ea(self, ea_id: str):
        \"\"\"注销EA连接\"\"\"
        if ea_id in self.ea_connections:
            session_id = self.ea_connections[ea_id]["session_id"]
            if session_id in self.ea_sessions:
                del self.ea_sessions[session_id]
            del self.ea_connections[ea_id]
            logger.info(f"EA注销: {ea_id}")
    
    def update_heartbeat(self, ea_id: str):
        \"\"\"更新EA心跳\"\"\"
        if ea_id in self.ea_connections:
            self.ea_connections[ea_id]["last_active"] = datetime.now()
    
    def update_trading_params(self, ea_id: str, symbol: str, timeframe: str):
        \"\"\"更新EA交易参数\"\"\"
        if ea_id in self.ea_connections:
            self.ea_connections[ea_id]["symbol"] = symbol
            self.ea_connections[ea_id]["timeframe"] = timeframe
    
    def get_ea_info(self, ea_id: str) -> Optional[Dict]:
        \"\"\"获取EA信息\"\"\"
        return self.ea_connections.get(ea_id)
    
    def get_all_active_ea(self) -> Dict[str, Dict]:
        \"\"\"获取所有活跃的EA\"\"\"
        active_ea = {}
        for ea_id, info in self.ea_connections.items():
            if info["status"] == "active":
                active_ea[ea_id] = info
        return active_ea
    
    def check_inactive_ea(self, timeout_minutes: int = 5) -> list:
        \"\"\"检查不活跃的EA\"\"\"
        inactive_ea = []
        now = datetime.now()
        
        for ea_id, info in self.ea_connections.items():
            last_active = info["last_active"]
            if (now - last_active).seconds > timeout_minutes * 60:
                info["status"] = "inactive"
                inactive_ea.append(ea_id)
        
        return inactive_ea
"""
    return lines, 'services/ea_connection.py'
