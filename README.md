# 智能体工作流可视化框架

一个完整的全栈智能体框架，支持实时工作流可视化展示。

## 🌟 项目特色

- **完整全栈架构**: 独立后端 + 独立前端，开箱即用
- **实时可视化**: WebSocket实时推送工作流执行状态
- **多智能体类型**: 支持默认、分析型、计算型等多种智能体
- **可扩展设计**: 模块化架构，易于添加新工具和智能体类型
- **美观界面**: 基于 Element Plus 的现代化 UI

## 📁 项目结构

```
agent-workflow-viz/
├── backend/                  # 后端项目
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI应用入口
│   │   ├── models.py        # 数据模型定义
│   │   ├── agent.py         # 智能体核心逻辑
│   │   ├── websocket.py     # WebSocket连接管理
│   │   └── tools.py         # 工具集合
│   ├── requirements.txt
│   └── README.md
└── frontend/                 # 前端项目
    ├── src/
    │   ├── App.vue          # 主应用组件
    │   └── main.js          # 应用入口
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── README.md
```

## 🛠 技术栈

### 后端
- Python 3.9+
- FastAPI - 高性能Web框架
- WebSocket - 实时通信
- uvicorn - ASGI服务器

### 前端
- Vue 3 - 渐进式JavaScript框架
- Vite - 新一代前端构建工具
- Element Plus - Vue 3 组件库
- Axios - HTTP客户端

## 🚀 快速开始

### 前置要求

- Python 3.9+
- Node.js 16+
- npm 或 yarn

### 一键启动

#### 1. 启动后端

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. 启动前端

**新开一个终端窗口**

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

#### 3. 访问应用

打开浏览器访问: http://localhost:3000

## 📖 使用教程

### 提交任务

1. 在左侧"任务提交"面板中输入任务描述
2. 选择智能体类型（默认、分析型、计算型）
3. 点击"提交任务"按钮

### 查看工作流

1. 任务提交后会自动选中并开始执行
2. 中间区域显示工作流节点式可视化
3. 每个节点显示步骤名称、状态、执行时长
4. 点击节点可展开查看详细日志和结果

### 智能体类型说明

#### 默认智能体 (default)
- 任务解析
- 数据收集
- 文本处理
- 格式转换
- 生成结果

#### 分析型智能体 (analyzer)
- 数据分析
- 模式识别
- 生成报告

#### 计算型智能体 (calculator)
- 提取表达式
- 执行计算
- 验证结果

### API文档

后端API文档地址: http://localhost:8000/docs

## 🔧 扩展开发

### 添加新工具

在 `backend/app/tools.py` 中创建新的工具类：

```python
class MyTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="my_tool",
            description="我的工具描述"
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        # 工具逻辑
        return {"result": "..."}

# 注册工具
tool_manager.register_tool(MyTool())
```

### 添加新智能体类型

在 `backend/app/agent.py` 中添加新的步骤配置：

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

## 📝 核心模块说明

### 后端模块

- **models.py**: 定义数据模型（任务、节点、消息等）
- **agent.py**: 智能体引擎，处理任务执行调度
- **websocket.py**: WebSocket连接管理，实时推送消息
- **tools.py**: 可被智能体调用的基础工具
- **main.py**: FastAPI应用入口，提供RESTful API

### 前端模块

- **App.vue**: 主应用组件，包含所有UI和逻辑
- **main.js**: 应用入口，初始化Vue应用
- **vite.config.js**: Vite配置，包含代理设置

## 🔌 WebSocket消息格式

### 节点更新消息

```json
{
  "type": "node_update",
  "task_id": "xxx",
  "node_id": "task_parse",
  "step_name": "任务解析",
  "status": "success",
  "log": "执行成功",
  "result": {...},
  "error": null,
  "timestamp": "2024-01-01T00:00:00"
}
```

### 工作流完成消息

```json
{
  "type": "workflow_complete",
  "task_id": "xxx",
  "status": "completed",
  "total_duration": 5.23,
  "node_count": 5,
  "success_count": 5,
  "failed_count": 0,
  "timestamp": "2024-01-01T00:00:00"
}
```

## 🐛 常见问题

### WebSocket连接失败

确保后端服务已启动在 `localhost:8000`

### 前端无法请求后端API

检查 `vite.config.js` 中的代理配置是否正确

### Python依赖安装失败

使用国内镜像源：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！