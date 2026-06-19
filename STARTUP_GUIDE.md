# 🚀 一键启动教程

本指南将帮助您快速启动智能体工作流可视化框架。

## 📋 前置要求

确保您的系统已安装以下软件：

- **Python 3.9 或更高版本**
- **Node.js 16 或更高版本**
- **npm 或 yarn** (随Node.js一起安装)

检查版本：

```bash
python --version    # 应该显示 Python 3.9+
node --version      # 应该显示 v16+
npm --version       # 应该显示 8.x+
```

## 🎯 快速启动（5分钟完成）

### 步骤1：启动后端服务

#### 1.1 进入后端目录

```bash
cd agent-workflow-viz/backend
```

#### 1.2 安装Python依赖

**Windows系统：**
```bash
pip install -r requirements.txt
```

**Linux/Mac系统（如需使用虚拟环境）：**
```bash
python -m venv venv
source venv/bin/activate    # Linux/Mac
# 或
venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

**如果下载速度慢，使用国内镜像源：**
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 1.3 启动后端服务

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**预期输出：**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

#### 1.4 验证后端服务

打开浏览器访问：http://localhost:8000/docs

您应该看到FastAPI的自动生成的API文档页面。

---

### 步骤2：启动前端服务

**重要：请保持后端服务运行，打开一个新的终端窗口！**

#### 2.1 进入前端目录

```bash
cd agent-workflow-viz/frontend
```

#### 2.2 安装Node.js依赖

```bash
npm install
```

**如果下载速度慢，使用淘宝镜像源：**
```bash
npm install --registry=https://registry.npmmirror.com
```

#### 2.3 启动前端开发服务器

```bash
npm run dev
```

**预期输出：**
```
  VITE v4.5.0  ready in 500 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
  ➜  press h to show help
```

#### 2.4 访问前端应用

打开浏览器访问：**http://localhost:3000**

---

## 🎨 使用教程

### 基本操作流程

#### 1. 提交任务

1. 在左侧"任务提交"面板中，找到"任务描述"输入框
2. 输入您想要执行的任务，例如：
   - "分析用户行为数据"
   - "计算数学表达式"
   - "处理文本内容"
3. 在"智能体类型"下拉框中选择类型：
   - **default（默认智能体）**: 完整的数据处理流程
   - **analyzer（分析型）**: 数据分析和报告生成
   - **calculator（计算型）**: 数学计算任务
4. 点击蓝色的"提交任务"按钮

#### 2. 查看工作流可视化

任务提交后，您将在中间区域看到工作流节点：

**节点状态说明：**

- ⏳ **等待中 (灰色)**: 节点已创建，等待执行
- 🔄 **执行中 (黄色，动画效果)**: 节点正在执行
- ✅ **成功 (绿色)**: 节点执行成功
- ❌ **失败 (红色)**: 节点执行失败

**每个节点显示：**
- 左侧图标：状态图标
- 步骤名称：如"任务解析"、"数据收集"
- 状态文本：当前状态描述
- 执行时长：耗时（秒）

#### 3. 查看节点详情

1. 点击任意节点下方的箭头图标（▼ 或 ▲）
2. 节点展开后，您可以查看：
   - **执行日志**: 每一步的详细日志
   - **执行结果**: JSON格式的结果数据
   - **错误信息**: 如果执行失败，会显示错误原因

#### 4. 查看实时日志

右侧"实时日志"面板会实时显示：

- 🔵 **蓝色**: 信息日志（任务状态更新等）
- 🟢 **绿色**: 成功日志（节点执行成功）
- 🔴 **红色**: 错误日志（节点执行失败）

每条日志包含时间戳和详细信息。

#### 5. 查看统计摘要

工作流底部会显示统计信息：

- **总节点数**: 工作流中的节点总数
- **成功**: 成功执行的节点数（绿色）
- **失败**: 失败的节点数（红色）
- **总耗时**: 整个工作流的总执行时间

---

## 🔄 高级使用技巧

### 1. 同时运行多个任务

1. 在左侧"历史任务"列表中，您可以点击任意任务切换查看
2. 每个任务会独立执行，不会相互干扰
3. 点击不同的任务可以查看各自的工作流状态

### 2. 实时监控任务执行

1. 提交任务后，不要关闭浏览器
2. WebSocket会自动推送实时更新
3. 您可以实时看到每个节点的状态变化

### 3. 清空日志

1. 在右侧日志面板右上角，点击"清空"按钮
2. 可以清空当前显示的所有日志

### 4. API文档使用

访问 http://localhost:8000/docs 可以：

- 查看所有可用的API端点
- 测试API接口
- 查看请求/响应格式

**常用API：**

- `POST /api/tasks`: 创建新任务
- `GET /api/tasks/{task_id}`: 获取任务详情
- `GET /api/tasks`: 列出所有任务
- `GET /api/tools`: 列出所有可用工具

---

## 🛠 故障排查

### 问题1：后端启动失败

**症状：**
```
ModuleNotFoundError: No module named 'fastapi'
```

**解决方案：**
```bash
cd backend
pip install -r requirements.txt
```

### 问题2：前端启动失败

**症状：**
```
Error: Cannot find module 'vue'
```

**解决方案：**
```bash
cd frontend
npm install
```

### 问题3：WebSocket连接失败

**症状：**
前端显示"未连接"状态

**解决方案：**
1. 确保后端服务正在运行（访问 http://localhost:8000/docs 测试）
2. 检查防火墙设置
3. 查看浏览器控制台错误信息（F12）

### 问题4：前端无法请求后端API

**症状：**
网络请求404或500错误

**解决方案：**
1. 确认后端和前端都在运行
2. 检查后端日志中的错误信息
3. 确认端口没有被占用（8000和3000）

### 问题5：端口被占用

**症状：**
```
Address already in use
```

**解决方案：**

**Windows:**
```bash
# 查找占用端口的进程
netstat -ano | findstr :8000
# 结束进程
taskkill /PID <进程ID> /F
```

**Linux/Mac:**
```bash
# 查找占用端口的进程
lsof -i :8000
# 结束进程
kill -9 <进程ID>
```

或者修改启动端口：
```bash
# 后端使用其他端口
python -m uvicorn app.main:app --reload --port 8001

# 前端使用其他端口
npm run dev -- --port 3001
```

---

## 📝 常见使用场景

### 场景1：数据处理任务

**任务描述：** "处理用户上传的文本数据"

**推荐智能体：** default

**预期输出：**
- 任务解析完成
- 相关数据收集完成
- 文本关键词提取完成
- 格式转换完成
- 最终结果生成完成

### 场景2：数据分析任务

**任务描述：** "分析本月销售数据趋势"

**推荐智能体：** analyzer

**预期输出：**
- 数据分析完成（字数统计等）
- 模式识别完成
- 分析报告生成完成

### 场景3：计算任务

**任务描述：** "计算复杂数学表达式"

**推荐智能体：** calculator

**预期输出：**
- 表达式提取完成
- 计算执行完成
- 结果验证完成

---

## 🎯 下一步

现在您已经成功启动了系统，您可以：

1. ✅ 尝试提交不同类型的任务
2. ✅ 观察工作流的实时执行过程
3. ✅ 查看节点的详细执行信息
4. ✅ 访问API文档了解更多接口
5. ✅ 根据需求扩展智能体功能

---

## 📞 获取帮助

如果遇到问题：

1. 查看本文档的"故障排查"部分
2. 查看项目README.md
3. 查看后端和前端的README.md
4. 查看浏览器控制台（F12）的错误信息
5. 查看后端终端的日志输出

---

**祝您使用愉快！🎉**