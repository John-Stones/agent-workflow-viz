# 🤖 AI集成指南

本指南将帮助您配置和使用真实AI模型来驱动智能体。

## 📋 目录

1. [AI模型概述](#ai模型概述)
2. [配置API密钥](#配置api密钥)
3. [支持的AI模型](#支持的ai模型)
4. [智能体类型说明](#智能体类型说明)
5. [使用示例](#使用示例)
6. [故障排查](#故障排查)

---

## 🎯 AI模型概述

本项目支持三种模式的智能体：

| 模式 | 特点 | API密钥 | 适用场景 |
|------|------|---------|---------|
| **模拟智能体** | 预定义规则，模拟执行 | ❌ 不需要 | 演示、学习框架 |
| **AI驱动智能体** | 真实AI模型，智能推理 | ✅ 需要 | 生产环境、真实任务 |
| **本地模型** | 本地运行，无需付费 | ❌ 不需要 | 离线环境、隐私要求 |

---

## 🔑 配置API密钥

### 步骤1：获取API密钥

#### OpenAI API密钥

1. 访问 [OpenAI Platform](https://platform.openai.com/api-keys)
2. 注册/登录账号
3. 创建新的API密钥
4. 复制密钥（格式：`sk-...`）

#### Claude API密钥

1. 访问 [Anthropic Console](https://console.anthropic.com/)
2. 注册/登录账号
3. 创建API密钥
4. 复制密钥（格式：`sk-ant-...`）

### 步骤2：配置环境变量

在 `backend` 目录下创建 `.env` 文件：

```bash
cd backend
cp .env.example .env
```

编辑 `.env` 文件，填入您的API密钥：

```env
# OpenAI API密钥
OPENAI_API_KEY=sk-your-openai-key-here

# Claude API密钥
CLAUDE_API_KEY=sk-ant-your-claude-key-here

# 默认AI模型（可选）
DEFAULT_AI_MODEL=openai
```

### 步骤3：安装AI SDK

```bash
cd backend

# 安装OpenAI SDK
pip install openai

# 安装Claude SDK
pip install anthropic

# 或者安装所有依赖
pip install -r requirements.txt
```

---

## 🤖 支持的AI模型

### 1. OpenAI GPT

**支持的模型：**
- `gpt-4` - 最强大的模型
- `gpt-4-turbo` - 平衡性能和成本
- `gpt-3.5-turbo` - 快速经济

**配置示例：**

```python
# 在 app/config.py 中
"openai": {
    "type": "openai",
    "model": "gpt-4-turbo",
    "api_key": OPENAI_API_KEY,
    "enabled": True
}
```

### 2. Anthropic Claude

**支持的模型：**
- `claude-3-opus-20240229` - 最强性能
- `claude-3-sonnet-20240229` - 平衡选择（推荐）
- `claude-3-haiku-20240307` - 快速响应

**配置示例：**

```python
"claude": {
    "type": "claude",
    "model": "claude-3-sonnet-20240229",
    "api_key": CLAUDE_API_KEY,
    "enabled": True
}
```

### 3. Ollama（本地模型）

**前置要求：**
1. 安装 [Ollama](https://ollama.ai/)
2. 下载模型：`ollama pull llama2`

**支持的模型：**
- `llama2` - 通用模型
- `mistral` - 高性能模型
- `codellama` - 代码生成

**配置示例：**

```python
"ollama": {
    "type": "ollama",
    "model": "llama2",
    "api_key": None,
    "enabled": True
}
```

---

## 📊 智能体类型说明

### 📦 模拟智能体（无需API密钥）

#### 1. 默认智能体 (`default`)

**特点：**
- 基础数据处理流程
- 使用模拟数据和固定步骤

**执行步骤：**
1. 任务解析
2. 数据收集
3. 文本处理
4. 格式转换
5. 生成结果

**适用场景：**
- 功能演示
- 学习框架架构
- 快速测试

#### 2. 分析型智能体 (`analyzer`)

**特点：**
- 数据分析与模式识别
- 生成分析报告

**执行步骤：**
1. 数据分析
2. 模式识别
3. 生成报告

**适用场景：**
- 数据分析演示
- 报告生成流程展示

#### 3. 计算型智能体 (`calculator`)

**特点：**
- 数学表达式计算
- 结果验证

**执行步骤：**
1. 提取表达式
2. 执行计算
3. 验证结果

**适用场景：**
- 计算器功能演示
- 数学运算测试

---

### 🤖 AI驱动智能体（需要API密钥）

#### 1. AI通用智能体 (`ai-default`)

**特点：**
- AI理解任务意图
- 动态生成执行计划
- 智能工具调用
- 生成详细报告

**使用的AI模型：** OpenAI GPT-3.5/4

**执行步骤：**
1. **AI任务分析** - 深入理解用户任务
2. **AI生成执行计划** - 动态规划步骤
3. **AI执行工具** - 智能调用和分析工具结果
4. **AI生成最终结果** - 整合信息生成报告

**适用场景：**
- 复杂任务处理
- 需要AI推理的场景
- 生产环境使用

**示例任务：**
```
"分析用户行为数据并生成洞察"
"撰写项目总结报告"
"研究最新技术趋势"
```

#### 2. AI分析智能体 (`ai-analyzer`)

**特点：**
- 深度数据分析
- Claude强大的理解能力
- 专业分析报告

**使用的AI模型：** Claude 3 Sonnet

**执行步骤：**
1. **AI深度分析** - 从多角度分析数据
2. **AI生成分析报告** - 结构化的专业报告

**适用场景：**
- 数据分析与洞察
- 业务报告生成
- 研究分析

**示例任务：**
```
"分析Q4销售数据并提供建议"
"分析用户留存率变化趋势"
"竞品产品分析"
```

#### 3. AI研究助手 (`ai-researcher`)

**特点：**
- 主题拆解与研究
- 文献综述
- 生成研究报告

**使用的AI模型：** OpenAI GPT-4

**执行步骤：**
1. **AI主题拆解** - 分解为研究子问题
2. **AI文献综述** - 总结相关研究
3. **AI生成研究报告** - 完整的研究报告

**适用场景：**
- 学术研究辅助
- 技术调研
- 行业报告

**示例任务：**
```
"研究大语言模型在医疗领域的应用"
"调研区块链技术发展趋势"
"分析人工智能在金融科技中的应用"
```

---

## 💡 使用示例

### 示例1：使用模拟智能体

**前端操作：**
1. 在"智能体类型"下拉框选择"默认智能体"
2. 输入任务："处理用户上传的文本"
3. 点击"提交任务"

**特点：**
- ⚡ 快速响应
- 💰 无需付费
- 🎯 适合演示

### 示例2：使用AI通用智能体

**前端操作：**
1. 在"智能体类型"下拉框选择"AI通用智能体"
2. 输入任务："分析电商用户购买行为并提供建议"
3. 点击"提交任务"

**特点：**
- 🧠 AI深度理解
- 📝 生成详细报告
- ⚠️ 需要API密钥

**执行过程：**
```
1. AI正在分析任务...
   ✅ 理解任务：电商用户行为分析

2. AI正在生成执行计划...
   ✅ 计划：数据收集 → 行为模式分析 → 洞察生成

3. AI正在执行工具...
   ✅ 提取关键词：购买, 偏好, 频率
   ✅ AI洞察：用户倾向于周末购买

4. AI正在生成最终结果...
   ✅ 完整报告已生成
```

### 示例3：使用AI分析智能体

**前端操作：**
1. 在"智能体类型"下拉框选择"AI分析智能体"
2. 输入任务："分析2024年市场趋势"
3. 点击"提交任务"

**特点：**
- 📊 深度数据分析
- 📈 趋势预测
- 🎯 专业洞察

**执行过程：**
```
1. AI正在深度分析...
   ✅ 数据特征：增长趋势明显

2. AI正在生成分析报告...
   ✅ 专业报告：包含摘要、详细发现、建议
```

### 示例4：使用AI研究助手

**前端操作：**
1. 在"智能体类型"下拉框选择"AI研究助手"
2. 输入任务："研究量子计算在密码学中的应用"
3. 点击"提交任务"

**特点：**
- 🔬 学术级研究
- 📚 文献综述
- 📄 完整研究报告

**执行过程：**
```
1. AI正在拆解研究主题...
   ✅ 子主题：量子算法、安全威胁、解决方案

2. AI正在生成文献综述...
   ✅ 综述：最新研究进展

3. AI正在生成研究报告...
   ✅ 完整报告：包含摘要、结论、建议
```

---

## 🔧 高级配置

### 修改使用的AI模型

编辑 `backend/app/config.py`：

```python
# 将 ai-default 智能体改为使用 Claude
AGENT_MODEL_MAPPING = {
    "ai-default": "claude",      # 改为Claude
    "ai-analyzer": "claude",
    "ai-researcher": "openai"
}
```

### 切换OpenAI模型

```python
"openai": {
    "type": "openai",
    "model": "gpt-4",  # 改为 GPT-4
    "api_key": OPENAI_API_KEY,
    "enabled": True
}
```

### 使用Ollama本地模型

```python
"ollama": {
    "type": "ollama",
    "model": "llama2",  # 或 mistral, codellama
    "api_key": None,
    "enabled": True
}
```

---

## 🐛 故障排查

### 问题1：AI调用失败

**错误信息：**
```
Error: API key not found
```

**解决方案：**
1. 检查 `.env` 文件是否正确配置
2. 确认API密钥格式正确
3. 重启后端服务

```bash
# 停止后端 (Ctrl+C)
# 重新启动
python -m uvicorn app.main:app --reload
```

### 问题2：依赖包未安装

**错误信息：**
```
ModuleNotFoundError: No module named 'openai'
```

**解决方案：**
```bash
pip install openai anthropic ollama
```

### 问题3：Ollama连接失败

**错误信息：**
```
Error: Could not connect to Ollama
```

**解决方案：**
1. 确保Ollama正在运行：
```bash
ollama serve
```

2. 确保已下载模型：
```bash
ollama pull llama2
```

### 问题4：API密钥权限不足

**错误信息：**
```
Error: Insufficient quota
```

**解决方案：**
1. 检查OpenAI账户余额
2. 访问 [OpenAI Usage](https://platform.openai.com/usage)
3. 充值或升级计划

### 问题5：降级到模拟模式

如果AI调用失败，系统会自动降级到模拟模式，确保任务可以完成。

**日志信息：**
```
[INFO] AI调用失败，降级到模拟模式
```

---

## 💰 成本估算

### OpenAI API定价（2024）

| 模型 | 输入 | 输出 |
|------|------|------|
| GPT-4 | $0.03/1K tokens | $0.06/1K tokens |
| GPT-4 Turbo | $0.01/1K tokens | $0.03/1K tokens |
| GPT-3.5 Turbo | $0.0005/1K tokens | $0.0015/1K tokens |

### Claude API定价

| 模型 | 输入 | 输出 |
|------|------|------|
| Claude 3 Opus | $0.015/1K tokens | $0.075/1K tokens |
| Claude 3 Sonnet | $0.003/1K tokens | $0.015/1K tokens |
| Claude 3 Haiku | $0.00025/1K tokens | $0.00125/1K tokens |

### Ollama本地模型

**成本：** 完全免费（本地运行）

**硬件要求：**
- CPU: 支持AVX2
- RAM: 8GB+ (建议16GB)
- GPU: 可选（加速）

---

## 📝 最佳实践

### 1. 选择合适的智能体类型

| 场景 | 推荐智能体 | 原因 |
|------|-----------|------|
| 功能演示 | 模拟智能体 | 快速、免费 |
| 学习架构 | 模拟智能体 | 易于理解 |
| 简单任务 | 模拟智能体 | 足够使用 |
| 复杂任务 | AI通用智能体 | AI推理能力 |
| 数据分析 | AI分析智能体 | 专用分析能力 |
| 研究调研 | AI研究助手 | 学术级研究 |
| 离线环境 | Ollama本地模型 | 无需网络 |

### 2. 优化API使用

- 使用更小的模型（如GPT-3.5）节省成本
- 限制max_tokens减少输出长度
- 调整temperature控制输出随机性
- 缓存常见任务的响应

### 3. 错误处理

- 实现降级机制（自动使用模拟模式）
- 设置合理的超时时间
- 记录API调用日志

### 4. 安全建议

- 不要将API密钥提交到代码仓库
- 使用环境变量管理密钥
- 定期轮换API密钥
- 监控API使用情况

---

## 🎓 进阶功能

### 自定义AI智能体

在 `backend/app/agent.py` 中添加新的智能体类型：

```python
def _add_my_custom_agent(self, workflow: AgentWorkflow):
    """自定义智能体"""
    ai_client = ai_model_manager.get_client("openai")

    async def my_custom_step(context):
        task = context["task"]

        response = await ai_client.chat_completion(
            messages=[
                {"role": "user", "content": f"自定义任务: {task}"}
            ],
            system_prompt="你是一个自定义智能体...",
            max_tokens=512
        )

        return {
            "result": response["content"]
        }

    workflow.add_step(AgentStep(
        step_id="my_custom_step",
        name="自定义步骤",
        handler=my_custom_step,
        timeout=30.0
    ))
```

---

## 📞 获取帮助

如果遇到问题：

1. 查看本文档的故障排查部分
2. 检查后端日志
3. 查看浏览器控制台错误
4. 访问AI模型官方文档：
   - [OpenAI Documentation](https://platform.openai.com/docs)
   - [Anthropic Documentation](https://docs.anthropic.com/)
   - [Ollama Documentation](https://github.com/ollama/ollama)

---

**现在您已经准备好使用真实AI模型了！🚀**