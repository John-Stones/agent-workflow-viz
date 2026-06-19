"""
WebSocket连接管理
处理前端WebSocket连接和消息推送
"""
from typing import Dict, Set, Optional
from fastapi import WebSocket
from .models import (
    WSMessage, TaskUpdateMessage, NodeUpdateMessage, WorkflowCompleteMessage,
    TaskStatus, NodeStatus
)
import json


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        # 活跃连接字典 {task_id: Set[WebSocket]}
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, task_id: str):
        """接受新的WebSocket连接"""
        await websocket.accept()

        if task_id not in self.active_connections:
            self.active_connections[task_id] = set()

        self.active_connections[task_id].add(websocket)

    def disconnect(self, websocket: WebSocket, task_id: str):
        """断开WebSocket连接"""
        if task_id in self.active_connections:
            self.active_connections[task_id].discard(websocket)

            # 如果该任务没有连接了，清理
            if not self.active_connections[task_id]:
                del self.active_connections[task_id]

    async def send_to_task(self, task_id: str, message: WSMessage):
        """向指定任务的所有连接发送消息"""
        if task_id in self.active_connections:
            disconnected = set()

            for connection in self.active_connections[task_id]:
                try:
                    await connection.send_json(message.dict())
                except Exception:
                    disconnected.add(connection)

            # 清理断开的连接
            for conn in disconnected:
                self.disconnect(conn, task_id)

    async def broadcast(self, message: WSMessage):
        """向所有连接广播消息"""
        for task_id in list(self.active_connections.keys()):
            await self.send_to_task(task_id, message)

    async def send_task_update(self, task_id: str, status: TaskStatus):
        """发送任务状态更新"""
        message = TaskUpdateMessage(
            task_id=task_id,
            status=status
        )
        await self.send_to_task(task_id, message)

    async def send_node_update(
        self,
        task_id: str,
        node_id: str,
        step_name: str,
        status: NodeStatus,
        log: Optional[str] = None,
        result: Optional[dict] = None,
        error: Optional[str] = None
    ):
        """发送节点状态更新"""
        message = NodeUpdateMessage(
            task_id=task_id,
            node_id=node_id,
            step_name=step_name,
            status=status,
            log=log,
            result=result,
            error=error
        )
        await self.send_to_task(task_id, message)

    async def send_workflow_complete(
        self,
        task_id: str,
        status: TaskStatus,
        total_duration: float,
        node_count: int,
        success_count: int,
        failed_count: int
    ):
        """发送工作流完成消息"""
        message = WorkflowCompleteMessage(
            task_id=task_id,
            status=status,
            total_duration=total_duration,
            node_count=node_count,
            success_count=success_count,
            failed_count=failed_count
        )
        await self.send_to_task(task_id, message)

    def get_active_tasks(self) -> Set[str]:
        """获取有活跃连接的任务ID集合"""
        return set(self.active_connections.keys())


# 创建全局连接管理器实例
manager = ConnectionManager()