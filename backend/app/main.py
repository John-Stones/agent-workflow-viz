"""
FastAPI主应用入口
提供RESTful API和WebSocket端点
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from .models import TaskRequest, TaskResponse, TaskStatus, WorkflowExecution
from .agent import agent_engine
from .websocket import manager
import asyncio

# 创建FastAPI应用
app = FastAPI(
    title="智能体工作流可视化框架",
    description="支持实时工作流可视化的智能体框架",
    version="1.0.0"
)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源（生产环境应该配置具体域名）
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== RESTful API ====================

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "智能体工作流可视化框架 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "active_tasks": len(agent_engine.active_workflows),
        "active_connections": len(manager.get_active_tasks())
    }


@app.post("/api/tasks", response_model=TaskResponse)
async def create_task(request: TaskRequest):
    """
    创建新任务

    - **task**: 用户任务描述
    - **agent_type**: 智能体类型 (default, analyzer, calculator)
    """
    task_id = agent_engine.create_task(request.task, request.agent_type)

    # 后台执行任务
    asyncio.create_task(agent_engine.execute_task(task_id))

    return TaskResponse(
        task_id=task_id,
        status=TaskStatus.PENDING,
        message="任务已创建，正在执行中..."
    )


@app.get("/api/tasks/{task_id}")
async def get_task(task_id: str):
    """
    获取任务详情

    - **task_id**: 任务ID
    """
    workflow = agent_engine.get_workflow(task_id)
    if workflow is None:
        return {"error": "任务不存在"}

    return {
        "task_id": task_id,
        "status": workflow.execution.status,
        "task": workflow.execution.task,
        "agent_type": workflow.execution.agent_type,
        "total_duration": workflow.execution.total_duration,
        "nodes": workflow.execution.nodes,
        "created_at": workflow.execution.created_at,
        "updated_at": workflow.execution.updated_at
    }


@app.get("/api/tasks")
async def list_tasks():
    """
    列出所有任务
    """
    tasks = []
    for task_id, workflow in agent_engine.active_workflows.items():
        tasks.append({
            "task_id": task_id,
            "task": workflow.execution.task,
            "agent_type": workflow.execution.agent_type,
            "status": workflow.execution.status,
            "total_duration": workflow.execution.total_duration,
            "node_count": len(workflow.execution.nodes),
            "created_at": workflow.execution.created_at
        })

    return {
        "count": len(tasks),
        "tasks": tasks
    }


@app.get("/api/tools")
async def list_tools():
    """
    列出所有可用工具
    """
    from .tools import tool_manager
    return {
        "tools": tool_manager.list_tools()
    }


# ==================== WebSocket API ====================

@app.websocket("/ws/{task_id}")
async def websocket_endpoint(websocket: WebSocket, task_id: str):
    """
    WebSocket端点

    用于实时推送工作流执行状态更新

    - **task_id**: 要监听的任务ID
    """
    await manager.connect(websocket, task_id)

    try:
        # 发送当前工作流状态（如果已存在）
        workflow = agent_engine.get_workflow(task_id)
        if workflow and workflow.execution.nodes:
            # 发送已存在的节点状态
            for node in workflow.execution.nodes:
                await manager.send_node_update(
                    task_id,
                    node.node_id,
                    node.step_name,
                    node.status,
                    log="\n".join(node.logs) if node.logs else None,
                    result=node.result,
                    error=node.error
                )

        # 保持连接，接收心跳或控制消息
        while True:
            data = await websocket.receive_text()
            # 可以处理客户端发送的控制消息
            # 例如：暂停、继续、取消任务等

    except WebSocketDisconnect:
        manager.disconnect(websocket, task_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket, task_id)


# ==================== 启动说明 ====================

if __name__ == "__main__":
    import uvicorn

    print("""
    ================================================
    智能体工作流可视化框架 - 后端服务
    ================================================

    启动命令: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

    API文档: http://localhost:8000/docs
    WebSocket测试: ws://localhost:8000/ws/{task_id}

    ================================================
    """)

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )