# 智能体工作流可视化框架 - 后端

基于 FastAPI + WebSocket 的智能体工作流可视化后端服务。

## 技术栈

- Python 3.9+
- FastAPI - 高性能Web框架
- WebSocket - 实时通信
- uvicorn - ASGI服务器

## 功能特性

- ✅ 智能体任务解析与调度
- ✅ 多种智能体类型支持（default, analyzer, calculator）
- ✅ WebSocket实时工作流状态推送
- ✅ 完整的节点状态管理
- ✅ 可扩展的工具系统
- ✅ RESTful API接口

## 项目结构

```
backend/
├── app/
│   ├── __init__.py      # 包初始化
│   ├── main.py          # FastAPI应用入口
│   ├── models.py        # 数据模型定义
│   ├── agent.py         # 智能体核心逻辑
│   ├── websocket.py     # WebSocket连接管理
│   └── tools.py         # 工具集合
├── requirements.txt     # Python依赖
└── README.md           # 本文件
```

## 快速启动

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 启动服务

```bash
# 方式1：使用uvicorn命令
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 方式2：直接运行main.py
python app/main.py
```

### 3. 访问服务

- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## API接口

### 创建任务

```bash
POST /api/tasks
Content-Type: application/json

{
  "task": "分析用户行为数据",
  "agent_type": "analyzer"
}
```

### 查询任务

```bash
GET /api/tasks/{task_id}
```

### 列出所有任务

```bash
GET /api/tasks
```

### WebSocket连接

```bash
WS /ws/{task_id}
```

## 智能体类型

### default（默认智能体）

1. 任务解析
2. 数据收集
3. 文本处理
4. 格式转换
5. 生成结果

### analyzer（分析型智能体）

1. 数据分析
2. 模式识别
3. 生成报告

### calculator（计算型智能体）

1. 提取表达式
2. 执行计算
3. 验证结果

## 扩展开发

### 添加新工具

在 `app/tools.py` 中继承 `BaseTool` 类：

```python
class MyTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="my_tool",
            description="我的工具描述"
        )

    def execute(self, param1: str, param2: int, **kwargs):
        # 工具逻辑
        return {"result": "..."}
```

然后在 `tool_manager` 中注册：

```python
tool_manager.register_tool(MyTool())
```

### 添加新智能体类型

在 `app/agent.py` 的 `AgentEngine` 类中添加新的步骤配置方法：

```python
def _add_my_steps(self, workflow: AgentWorkflow):
    # 添加步骤
    async def my_step(context):
        # 步骤逻辑
        return {"result": "..."}

    workflow.add_step(AgentStep(
        step_id="my_step",
        name="我的步骤",
        handler=my_step,
        timeout=10.0
    ))
```

然后在 `create_task` 方法中添加对新类型的支持。