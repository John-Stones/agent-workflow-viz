"""
AI模型配置文件
配置不同的AI模型和API密钥
"""
import os
from typing import Dict, Any

# ==================== AI模型配置 ====================

# 从环境变量读取API密钥
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "")

# AI模型配置字典
AI_CONFIG: Dict[str, Dict[str, Any]] = {
    # OpenAI配置
    "openai": {
        "type": "openai",
        "model": "gpt-3.5-turbo",  # 可选: gpt-4, gpt-4-turbo, gpt-3.5-turbo
        "api_key": OPENAI_API_KEY,
        "enabled": bool(OPENAI_API_KEY),
        "description": "OpenAI GPT模型"
    },

    # Claude配置
    "claude": {
        "type": "claude",
        "model": "claude-3-sonnet-20240229",  # 可选: claude-3-opus-20240229, claude-3-haiku-20240307
        "api_key": CLAUDE_API_KEY,
        "enabled": bool(CLAUDE_API_KEY),
        "description": "Anthropic Claude模型"
    },

    # Ollama配置（本地模型）
    "ollama": {
        "type": "ollama",
        "model": "llama2",  # 可选: llama2, mistral, codellama 等
        "api_key": None,  # Ollama不需要API密钥
        "enabled": True,  # 默认启用（需要本地运行Ollama）
        "description": "本地Ollama模型"
    },

    # 模拟配置（演示模式）
    "mock": {
        "type": "mock",
        "model": "mock-model",
        "api_key": None,
        "enabled": True,  # 总是启用
        "description": "模拟AI模型（用于演示）"
    }
}

# 默认使用的AI模型配置
DEFAULT_AI_MODEL = os.getenv("DEFAULT_AI_MODEL", "mock")

# 可用的智能体类型
AGENT_TYPES = {
    "default": "默认智能体（模拟）",
    "analyzer": "分析型智能体（模拟）",
    "calculator": "计算型智能体（模拟）",
    "ai-default": "AI驱动智能体（通用）",
    "ai-analyzer": "AI分析智能体",
    "ai-researcher": "AI研究助手",
    "ai-coder": "AI编程助手"
}

# 智能体类型与AI模型映射
AGENT_MODEL_MAPPING = {
    "ai-default": "openai",      # 默认使用OpenAI
    "ai-analyzer": "claude",     # 分析用Claude
    "ai-researcher": "openai",   # 研究用OpenAI
    "ai-coder": "openai"         # 编码用OpenAI
}

# ==================== 工具配置 ====================

# 可用工具列表
AVAILABLE_TOOLS = [
    "text_processor",    # 文本处理
    "data_query",        # 数据查询
    "format_converter",  # 格式转换
    "calculator",        # 计算
    "web_search",        # 网络搜索（需要API）
    "code_execute"       # 代码执行
]

# ==================== 其他配置 ====================

# 任务超时时间（秒）
DEFAULT_TASK_TIMEOUT = 300

# 最大重试次数
MAX_RETRIES = 3

# 日志级别
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# CORS配置
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")

# WebSocket配置
WS_HEARTBEAT_INTERVAL = 30  # 秒