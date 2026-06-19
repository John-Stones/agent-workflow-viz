"""
数据模型定义
定义智能体工作流相关的所有数据结构
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


# ==================== 枚举定义 ====================

class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"      # 等待中
    RUNNING = "running"      # 执行中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"        # 失败


class NodeStatus(str, Enum):
    """节点状态枚举"""
    PENDING = "pending"      # 等待中
    RUNNING = "running"      # 执行中
    SUCCESS = "success"      # 成功
    FAILED = "failed"        # 失败
    SKIPPED = "skipped"      # 跳过


# ==================== 请求/响应模型 ====================

class TaskRequest(BaseModel):
    """任务提交请求"""
    task: str = Field(..., description="用户任务描述", min_length=1)
    agent_type: str = Field(default="default", description="智能体类型")


class TaskResponse(BaseModel):
    """任务提交响应"""
    task_id: str = Field(..., description="任务ID")
    status: TaskStatus = Field(..., description="任务状态")
    message: str = Field(..., description="响应消息")


# ==================== 核心数据模型 ====================

class WorkflowNode(BaseModel):
    """工作流节点模型"""
    node_id: str = Field(..., description="节点ID")
    step_name: str = Field(..., description="步骤名称")
    status: NodeStatus = Field(default=NodeStatus.PENDING, description="节点状态")
    start_time: Optional[datetime] = Field(None, description="开始时间")
    end_time: Optional[datetime] = Field(None, description="结束时间")
    duration: Optional[float] = Field(None, description="执行时长（秒）")
    logs: List[str] = Field(default_factory=list, description="节点日志")
    result: Optional[Dict[str, Any]] = Field(None, description="节点执行结果")
    error: Optional[str] = Field(None, description="错误信息")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class WorkflowExecution(BaseModel):
    """工作流执行记录"""
    task_id: str = Field(..., description="任务ID")
    task: str = Field(..., description="原始任务")
    agent_type: str = Field(..., description="智能体类型")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="任务状态")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")
    nodes: List[WorkflowNode] = Field(default_factory=list, description="工作流节点列表")
    total_duration: Optional[float] = Field(None, description="总执行时长（秒）")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# ==================== WebSocket 消息模型 ====================

class WSMessage(BaseModel):
    """WebSocket消息基类"""
    type: str = Field(..., description="消息类型")
    task_id: str = Field(..., description="任务ID")


class TaskUpdateMessage(WSMessage):
    """任务状态更新消息"""
    type: str = "task_update"
    status: TaskStatus = Field(..., description="任务状态")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")


class NodeUpdateMessage(WSMessage):
    """节点状态更新消息"""
    type: str = "node_update"
    node_id: str = Field(..., description="节点ID")
    step_name: str = Field(..., description="步骤名称")
    status: NodeStatus = Field(..., description="节点状态")
    log: Optional[str] = Field(None, description="日志内容")
    result: Optional[Dict[str, Any]] = Field(None, description="执行结果")
    error: Optional[str] = Field(None, description="错误信息")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")


class WorkflowCompleteMessage(WSMessage):
    """工作流完成消息"""
    type: str = "workflow_complete"
    status: TaskStatus = Field(..., description="最终状态")
    total_duration: float = Field(..., description="总时长（秒）")
    node_count: int = Field(..., description="节点数量")
    success_count: int = Field(..., description="成功节点数")
    failed_count: int = Field(..., description="失败节点数")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")