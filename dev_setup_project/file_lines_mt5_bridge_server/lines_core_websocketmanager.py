def file_lines():
    # core/websocket_manager.py  - WebSocket连接管理
    lines = """from typing import Dict, List
from fastapi import WebSocket
import asyncio
from datetime import datetime, timedelta
from app.utils.logger import get_logger

logger = get_logger(__name__)

class ConnectionManager:
    \"\"\"WebSocket连接管理器\"\"\"
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_info: Dict[str, Dict] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        \"\"\"建立连接\"\"\"
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.connection_info[client_id] = {
            "connected_at": datetime.now(),
            "last_heartbeat": datetime.now(),
            "status": "connected"
        }
        logger.info(f"客户端 {client_id} 已连接")
    
    def disconnect(self, client_id: str):
        \"\"\"断开连接\"\"\"
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.connection_info:
            del self.connection_info[client_id]
        logger.info(f"客户端 {client_id} 已断开")
    
    async def send_personal_message(self, message: dict, client_id: str):
        \"\"\"发送私密消息\"\"\"
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            await websocket.send_json(message)
    
    async def broadcast(self, message: dict):
        \"\"\"广播消息\"\"\"
        for connection in self.active_connections.values():
            await connection.send_json(message)
    
    def update_heartbeat(self, client_id: str):
        \"\"\"更新心跳时间\"\"\"
        if client_id in self.connection_info:
            self.connection_info[client_id]["last_heartbeat"] = datetime.now()
    
    def check_heartbeat(self, timeout_seconds: int = 60) -> List[str]:
        \"\"\"检查心跳，返回超时的客户端ID\"\"\"
        timeout_clients = []
        now = datetime.now()
        
        for client_id, info in self.connection_info.items():
            last_heartbeat = info.get("last_heartbeat")
            if last_heartbeat and (now - last_heartbeat).seconds > timeout_seconds:
                timeout_clients.append(client_id)
                info["status"] = "timeout"
        
        return timeout_clients
"""
    return lines, 'core/websocket_manager.py'
    