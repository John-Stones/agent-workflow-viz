<template>
  <div id="app">
    <el-container>
      <!-- 头部 -->
      <el-header class="app-header">
        <h1>🤖 智能体工作流可视化</h1>
        <div class="header-info">
          <el-tag :type="connectionStatus === 'connected' ? 'success' : 'danger'" size="small">
            {{ connectionStatus === 'connected' ? '已连接' : '未连接' }}
          </el-tag>
        </div>
      </el-header>

      <el-container>
        <!-- 侧边栏 -->
        <el-aside width="300px" class="app-aside">
          <el-card shadow="never">
            <template #header>
              <span>任务提交</span>
            </template>

            <el-form :model="taskForm" label-position="top">
              <el-form-item label="任务描述">
                <el-input
                  v-model="taskForm.task"
                  type="textarea"
                  :rows="4"
                  placeholder="请输入任务描述..."
                  clearable
                />
              </el-form-item>

              <el-form-item label="智能体类型">
                <el-select v-model="taskForm.agentType" style="width: 100%">
                  <el-option-group label="📦 模拟智能体（无需API密钥）">
                    <el-option label="默认智能体" value="default" />
                    <el-option label="分析型智能体" value="analyzer" />
                    <el-option label="计算型智能体" value="calculator" />
                  </el-option-group>
                  <el-option-group label="🤖 AI驱动智能体（需要API密钥）">
                    <el-option label="AI通用智能体" value="ai-default" />
                    <el-option label="AI分析智能体" value="ai-analyzer" />
                    <el-option label="AI研究助手" value="ai-researcher" />
                  </el-option-group>
                </el-select>
                <div class="agent-type-tip">
                  <el-icon><InfoFilled /></el-icon>
                  <span>{{ getAgentTypeTip(taskForm.agentType) }}</span>
                </div>
              </el-form-item>

              <el-form-item>
                <el-button
                  type="primary"
                  style="width: 100%"
                  :loading="submitting"
                  @click="submitTask"
                >
                  提交任务
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>

          <el-card shadow="never" class="task-list-card">
            <template #header>
              <span>历史任务</span>
            </template>

            <div class="task-list">
              <div
                v-for="item in taskList"
                :key="item.task_id"
                class="task-item"
                :class="{ active: currentTaskId === item.task_id }"
                @click="selectTask(item.task_id)"
              >
                <div class="task-item-header">
                  <el-tag
                    :type="getStatusType(item.status)"
                    size="small"
                  >
                    {{ getStatusText(item.status) }}
                  </el-tag>
                </div>
                <div class="task-item-content">{{ item.task }}</div>
              </div>
            </div>
          </el-card>
        </el-aside>

        <!-- 主内容区 -->
        <el-main>
          <el-card v-if="currentTaskId" shadow="never">
            <template #header>
              <div class="workflow-header">
                <span>工作流可视化</span>
                <el-tag v-if="currentWorkflow" :type="getStatusType(currentWorkflow.status)">
                  {{ getStatusText(currentWorkflow.status) }}
                </el-tag>
              </div>
            </template>

            <!-- 工作流节点展示 -->
            <div v-if="currentWorkflow && currentWorkflow.nodes.length > 0" class="workflow-nodes">
              <div
                v-for="node in currentWorkflow.nodes"
                :key="node.node_id"
                class="workflow-node"
                :class="getNodeStatusClass(node.status)"
              >
                <div class="node-header">
                  <div class="node-icon">{{ getNodeIcon(node.status) }}</div>
                  <div class="node-title">
                    <div class="node-name">{{ node.step_name }}</div>
                    <div class="node-status">{{ getNodeStatusText(node.status) }}</div>
                  </div>
                  <div class="node-duration">
                    {{ node.duration ? `${node.duration.toFixed(2)}s` : '-' }}
                  </div>
                </div>

                <!-- 节点展开详情 -->
                <el-collapse-transition>
                  <div v-if="expandedNodes.includes(node.node_id)" class="node-details">
                    <el-divider />
                    <div v-if="node.logs.length > 0" class="node-logs">
                      <div class="node-detail-title">执行日志:</div>
                      <div v-for="(log, idx) in node.logs" :key="idx" class="log-line">{{ log }}</div>
                    </div>
                    <div v-if="node.result" class="node-result">
                      <div class="node-detail-title">执行结果:</div>
                      <pre class="result-json">{{ JSON.stringify(node.result, null, 2) }}</pre>
                    </div>
                    <div v-if="node.error" class="node-error">
                      <div class="node-detail-title">错误信息:</div>
                      <div class="error-text">{{ node.error }}</div>
                    </div>
                  </div>
                </el-collapse-transition>

                <div class="node-toggle" @click="toggleNode(node.node_id)">
                  <el-icon>
                    <component :is="expandedNodes.includes(node.node_id) ? 'ArrowUp' : 'ArrowDown'" />
                  </el-icon>
                </div>
              </div>
            </div>

            <el-empty v-else description="等待任务执行..." />

            <!-- 工作流摘要 -->
            <div v-if="currentWorkflow" class="workflow-summary">
              <el-divider />
              <el-row :gutter="20">
                <el-col :span="6">
                  <el-statistic title="总节点数" :value="currentWorkflow.nodes.length" />
                </el-col>
                <el-col :span="6">
                  <el-statistic
                    title="成功"
                    :value="getSuccessCount()"
                    suffix="个"
                  >
                    <template #prefix>
                      <el-icon color="#67C23A"><SuccessFilled /></el-icon>
                    </template>
                  </el-statistic>
                </el-col>
                <el-col :span="6">
                  <el-statistic
                    title="失败"
                    :value="getFailedCount()"
                    suffix="个"
                  >
                    <template #prefix>
                      <el-icon color="#F56C6C"><CircleCloseFilled /></el-icon>
                    </template>
                  </el-statistic>
                </el-col>
                <el-col :span="6">
                  <el-statistic
                    title="总耗时"
                    :value="currentWorkflow.total_duration || 0"
                    suffix="秒"
                    :precision="2"
                  >
                    <template #prefix>
                      <el-icon><Timer /></el-icon>
                    </template>
                  </el-statistic>
                </el-col>
              </el-row>
            </div>
          </el-card>

          <el-empty v-else description="请选择一个任务查看工作流" />
        </el-main>

        <!-- 日志面板 -->
        <el-aside width="350px" class="log-aside">
          <el-card shadow="never" class="log-card">
            <template #header>
              <div class="log-header">
                <span>实时日志</span>
                <el-button link @click="clearLogs">清空</el-button>
              </div>
            </template>

            <div class="log-container" ref="logContainer">
              <div
                v-for="(log, idx) in logs"
                :key="idx"
                class="log-entry"
                :class="log.type"
              >
                <span class="log-time">{{ formatTime(log.timestamp) }}</span>
                <span class="log-message">{{ log.message }}</span>
              </div>
            </div>
          </el-card>
        </el-aside>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import {
  ArrowUp, ArrowDown, SuccessFilled, CircleCloseFilled, Timer, InfoFilled
} from '@element-plus/icons-vue'

// ==================== 状态定义 ====================

const connectionStatus = ref('disconnected')
const currentTaskId = ref('')
const currentWorkflow = ref(null)
const taskForm = reactive({
  task: '',
  agentType: 'default'
})
const submitting = ref(false)
const taskList = ref([])
const logs = ref([])
const expandedNodes = ref([])
const logContainer = ref(null)
let ws = null

// ==================== 方法定义 ====================

// 提交任务
const submitTask = async () => {
  if (!taskForm.task.trim()) {
    ElMessage.warning('请输入任务描述')
    return
  }

  submitting.value = true

  try {
    const response = await axios.post('/api/tasks', {
      task: taskForm.task,
      agent_type: taskForm.agentType
    })

    ElMessage.success('任务已提交')

    // 选择新任务
    selectTask(response.data.task_id)

    // 清空表单
    taskForm.task = ''

  } catch (error) {
    ElMessage.error('任务提交失败: ' + error.message)
  } finally {
    submitting.value = false
  }
}

// 选择任务
const selectTask = async (taskId) => {
  currentTaskId.value = taskId

  // 关闭之前的WebSocket连接
  if (ws) {
    ws.close()
  }

  // 建立新的WebSocket连接
  connectWebSocket(taskId)

  // 获取任务详情
  await fetchTaskDetail(taskId)
}

// 获取任务详情
const fetchTaskDetail = async (taskId) => {
  try {
    const response = await axios.get(`/api/tasks/${taskId}`)
    currentWorkflow.value = response.data
  } catch (error) {
    console.error('获取任务详情失败:', error)
  }
}

// 建立WebSocket连接
const connectWebSocket = (taskId) => {
  const wsUrl = `ws://localhost:8000/ws/${taskId}`

  ws = new WebSocket(wsUrl)

  ws.onopen = () => {
    connectionStatus.value = 'connected'
    addLog('info', `WebSocket 已连接: ${taskId}`)
  }

  ws.onmessage = (event) => {
    const message = JSON.parse(event.data)
    handleWSMessage(message)
  }

  ws.onerror = (error) => {
    console.error('WebSocket error:', error)
    addLog('error', 'WebSocket 连接错误')
  }

  ws.onclose = () => {
    connectionStatus.value = 'disconnected'
    addLog('info', 'WebSocket 已断开')
  }
}

// 处理WebSocket消息
const handleWSMessage = (message) => {
  switch (message.type) {
    case 'task_update':
      addLog('info', `任务状态更新: ${message.status}`)
      if (currentWorkflow.value) {
        currentWorkflow.value.status = message.status
      }
      break

    case 'node_update':
      addLog('success', `${message.step_name}: ${message.status}`)
      updateNode(message)
      break

    case 'workflow_complete':
      addLog('info', `工作流完成: ${message.status}`)
      if (currentWorkflow.value) {
        currentWorkflow.value.status = message.status
        currentWorkflow.value.total_duration = message.total_duration
      }
      break
  }
}

// 更新节点状态
const updateNode = (message) => {
  if (!currentWorkflow.value) return

  let node = currentWorkflow.value.nodes.find(n => n.node_id === message.node_id)

  if (!node) {
    node = {
      node_id: message.node_id,
      step_name: message.step_name,
      status: message.status,
      logs: [],
      result: null,
      error: null,
      start_time: null,
      end_time: null,
      duration: null
    }
    currentWorkflow.value.nodes.push(node)
  }

  node.status = message.status

  if (message.log) {
    node.logs.push(message.log)
  }

  if (message.result) {
    node.result = message.result
  }

  if (message.error) {
    node.error = message.error
  }
}

// 添加日志
const addLog = (type, message) => {
  logs.value.push({
    type,
    message,
    timestamp: new Date()
  })

  // 滚动到底部
  nextTick(() => {
    if (logContainer.value) {
      logContainer.value.scrollTop = logContainer.value.scrollHeight
    }
  })
}

// 清空日志
const clearLogs = () => {
  logs.value = []
}

// 切换节点展开状态
const toggleNode = (nodeId) => {
  const idx = expandedNodes.value.indexOf(nodeId)
  if (idx > -1) {
    expandedNodes.value.splice(idx, 1)
  } else {
    expandedNodes.value.push(nodeId)
  }
}

// 获取状态类型
const getStatusType = (status) => {
  const types = {
    'pending': 'info',
    'running': 'warning',
    'completed': 'success',
    'failed': 'danger'
  }
  return types[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const texts = {
    'pending': '等待中',
    'running': '执行中',
    'completed': '已完成',
    'failed': '失败'
  }
  return texts[status] || status
}

// 获取节点状态类
const getNodeStatusClass = (status) => {
  return `node-${status}`
}

// 获取节点图标
const getNodeIcon = (status) => {
  const icons = {
    'pending': '⏳',
    'running': '🔄',
    'success': '✅',
    'failed': '❌',
    'skipped': '⏭️'
  }
  return icons[status] || '📦'
}

// 获取节点状态文本
const getNodeStatusText = (status) => {
  const texts = {
    'pending': '等待中',
    'running': '执行中',
    'success': '成功',
    'failed': '失败',
    'skipped': '跳过'
  }
  return texts[status] || status
}

// 获取成功节点数
const getSuccessCount = () => {
  if (!currentWorkflow.value) return 0
  return currentWorkflow.value.nodes.filter(n => n.status === 'success').length
}

// 获取失败节点数
const getFailedCount = () => {
  if (!currentWorkflow.value) return 0
  return currentWorkflow.value.nodes.filter(n => n.status === 'failed').length
}

// 格式化时间
const formatTime = (date) => {
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  return `${hours}:${minutes}:${seconds}`
}

// 获取智能体类型提示
const getAgentTypeTip = (agentType) => {
  const tips = {
    'default': '基础数据处理流程，无需配置',
    'analyzer': '数据分析与报告生成，无需配置',
    'calculator': '数学计算任务，无需配置',
    'ai-default': '使用AI模型理解任务并生成执行计划（需要OpenAI/Claude API密钥）',
    'ai-analyzer': 'AI深度数据分析与洞察（需要Claude API密钥）',
    'ai-researcher': 'AI研究助手，生成研究报告（需要OpenAI API密钥）'
  }
  return tips[agentType] || ''
}

// 加载任务列表
const loadTaskList = async () => {
  try {
    const response = await axios.get('/api/tasks')
    taskList.value = response.data.tasks || []
  } catch (error) {
    console.error('加载任务列表失败:', error)
  }
}

// ==================== 生命周期 ====================

onMounted(() => {
  loadTaskList()

  // 定时刷新任务列表
  setInterval(() => {
    loadTaskList()
  }, 5000)
})
</script>

<style scoped>
#app {
  height: 100vh;
  background-color: #f5f7fa;
}

.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}

.app-header h1 {
  margin: 0;
  font-size: 24px;
}

.app-aside {
  background-color: #fff;
  padding: 20px;
  border-right: 1px solid #e4e7ed;
  overflow-y: auto;
}

.task-list-card {
  margin-top: 20px;
}

.task-list {
  max-height: 400px;
  overflow-y: auto;
}

.agent-type-tip {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #909399;
  margin-top: 6px;
  line-height: 1.4;
}

.task-item {
  padding: 10px;
  border-radius: 4px;
  cursor: pointer;
  margin-bottom: 8px;
  border: 1px solid #e4e7ed;
  transition: all 0.3s;
}

.task-item:hover {
  background-color: #f5f7fa;
  border-color: #409eff;
}

.task-item.active {
  background-color: #ecf5ff;
  border-color: #409eff;
}

.task-item-header {
  margin-bottom: 5px;
}

.task-item-content {
  font-size: 14px;
  color: #606266;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.workflow-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.workflow-nodes {
  margin-top: 20px;
}

.workflow-node {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
  transition: all 0.3s;
}

.workflow-node.node-pending {
  border-color: #909399;
  background-color: #f4f4f5;
}

.workflow-node.node-running {
  border-color: #e6a23c;
  background-color: #fdf6ec;
  animation: pulse 2s infinite;
}

.workflow-node.node-success {
  border-color: #67c23a;
  background-color: #f0f9ff;
}

.workflow-node.node-failed {
  border-color: #f56c6c;
  background-color: #fef0f0;
}

@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(230, 162, 60, 0.4);
  }
  50% {
    box-shadow: 0 0 0 10px rgba(230, 162, 60, 0);
  }
}

.node-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.node-icon {
  font-size: 24px;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #fff;
  border-radius: 50%;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.node-title {
  flex: 1;
}

.node-name {
  font-weight: bold;
  font-size: 16px;
  color: #303133;
}

.node-status {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.node-duration {
  font-size: 14px;
  color: #67c23a;
  font-weight: bold;
}

.node-details {
  margin-top: 16px;
  padding-top: 16px;
}

.node-logs {
  margin-bottom: 16px;
}

.log-line {
  padding: 4px 8px;
  background-color: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 4px;
  font-size: 13px;
  color: #606266;
}

.node-result {
  margin-bottom: 16px;
}

.result-json {
  background-color: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
  font-size: 12px;
  overflow-x: auto;
  margin: 8px 0;
}

.node-error {
  margin-bottom: 16px;
}

.error-text {
  padding: 8px;
  background-color: #fef0f0;
  border-left: 4px solid #f56c6c;
  color: #f56c6c;
  border-radius: 4px;
}

.node-toggle {
  text-align: center;
  margin-top: 8px;
  cursor: pointer;
  color: #409eff;
}

.node-toggle:hover {
  opacity: 0.8;
}

.workflow-summary {
  margin-top: 20px;
}

.log-aside {
  background-color: #fff;
  padding: 20px;
  border-left: 1px solid #e4e7ed;
}

.log-card {
  height: 100%;
}

.log-card :deep(.el-card__body) {
  height: calc(100% - 57px);
  padding: 0;
}

.log-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.log-container {
  height: 100%;
  max-height: calc(100vh - 100px);
  overflow-y: auto;
  padding: 16px;
  background-color: #f5f7fa;
}

.log-entry {
  padding: 8px 12px;
  margin-bottom: 8px;
  border-radius: 4px;
  font-size: 13px;
  line-height: 1.5;
}

.log-entry.info {
  background-color: #ecf5ff;
  color: #409eff;
}

.log-entry.success {
  background-color: #f0f9ff;
  color: #67c23a;
}

.log-entry.error {
  background-color: #fef0f0;
  color: #f56c6c;
}

.log-time {
  margin-right: 8px;
  opacity: 0.7;
  font-size: 12px;
}

.log-message {
  word-break: break-word;
}
</style>