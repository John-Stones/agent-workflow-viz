# 智能体工作流可视化 - 前端

基于 Vue 3 + Vite + Element Plus 的智能体工作流可视化前端应用。

## 技术栈

- Vue 3 - 渐进式JavaScript框架
- Vite - 新一代前端构建工具
- Element Plus - Vue 3 组件库
- Axios - HTTP客户端
- WebSocket - 实时通信

## 功能特性

- ✅ 任务提交面板
- ✅ 工作流节点式可视化
- ✅ 实时日志面板
- ✅ WebSocket实时数据推送
- ✅ 响应式布局
- ✅ 美观的UI界面

## 快速启动

### 1. 安装依赖

```bash
cd frontend
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

### 3. 访问应用

打开浏览器访问: http://localhost:3000

## 构建生产版本

```bash
npm run build
```

构建后的文件在 `dist/` 目录中。

## 组件说明

### App.vue

主应用组件，包含：

- **任务提交面板**: 输入任务描述，选择智能体类型
- **工作流可视化**: 展示智能体执行流程，节点状态实时更新
- **实时日志面板**: 显示每一步执行日志

### WebSocket连接

前端通过WebSocket与后端建立实时连接：

```javascript
const ws = new WebSocket(`ws://localhost:8000/ws/${taskId}`)
```

接收的消息类型：

- `task_update`: 任务状态更新
- `node_update`: 节点状态更新
- `workflow_complete`: 工作流完成

## 界面说明

### 左侧侧边栏

- 任务提交表单
- 历史任务列表

### 中间主内容区

- 工作流节点可视化
- 节点状态展示（等待、执行中、成功、失败）
- 节点详情展开查看
- 工作流统计摘要

### 右侧日志面板

- 实时执行日志
- 不同类型日志着色显示

## 自定义配置

### 修改后端地址

在 `vite.config.js` 中修改代理配置：

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',  // 修改后端地址
      changeOrigin: true
    }
  }
}
```