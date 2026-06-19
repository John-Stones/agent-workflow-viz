"""
AI模型集成模块
支持多种AI模型：OpenAI、Claude、本地模型
"""
import os
import asyncio
from typing import Dict, Any, Optional, List
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class AIModelType(str, Enum):
    """AI模型类型"""
    OPENAI = "openai"
    CLAUDE = "claude"
    OLLAMA = "ollama"
    MOCK = "mock"  # 模拟模式


class AIModelClient:
    """AI模型客户端基类"""

    def __init__(self, model_type: AIModelType, model_name: str, api_key: Optional[str] = None):
        self.model_type = model_type
        self.model_name = model_name
        self.api_key = api_key
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        """初始化客户端"""
        if self.model_type == AIModelType.OPENAI:
            self._init_openai()
        elif self.model_type == AIModelType.CLAUDE:
            self._init_claude()
        elif self.model_type == AIModelType.OLLAMA:
            self._init_ollama()
        elif self.model_type == AIModelType.MOCK:
            self._init_mock()

    def _init_openai(self):
        """初始化OpenAI客户端"""
        try:
            import openai
            self.client = openai.AsyncOpenAI(api_key=self.api_key)
            logger.info(f"OpenAI client initialized with model: {self.model_name}")
        except ImportError:
            logger.error("OpenAI package not installed. Run: pip install openai")
            raise

    def _init_claude(self):
        """初始化Claude客户端"""
        try:
            import anthropic
            self.client = anthropic.AsyncAnthropic(api_key=self.api_key)
            logger.info(f"Claude client initialized with model: {self.model_name}")
        except ImportError:
            logger.error("Anthropic package not installed. Run: pip install anthropic")
            raise

    def _init_ollama(self):
        """初始化Ollama客户端"""
        try:
            import ollama
            self.client = ollama.AsyncClient()
            logger.info(f"Ollama client initialized with model: {self.model_name}")
        except ImportError:
            logger.error("Ollama package not installed. Run: pip install ollama")
            raise

    def _init_mock(self):
        """初始化模拟客户端"""
        self.client = "mock"
        logger.info("Mock AI client initialized")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs
    ) -> Dict[str, Any]:
        """
        聊天补全

        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            system_prompt: 系统提示词
            temperature: 温度参数（0-2）
            max_tokens: 最大token数

        Returns:
            {"content": "...", "usage": {...}}
        """
        if self.model_type == AIModelType.OPENAI:
            return await self._openai_chat(messages, system_prompt, temperature, max_tokens, **kwargs)
        elif self.model_type == AIModelType.CLAUDE:
            return await self._claude_chat(messages, system_prompt, temperature, max_tokens, **kwargs)
        elif self.model_type == AIModelType.OLLAMA:
            return await self._ollama_chat(messages, system_prompt, temperature, max_tokens, **kwargs)
        elif self.model_type == AIModelType.MOCK:
            return await self._mock_chat(messages, system_prompt, temperature, max_tokens, **kwargs)
        else:
            raise ValueError(f"Unsupported model type: {self.model_type}")

    async def _openai_chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> Dict[str, Any]:
        """OpenAI聊天补全"""
        if system_prompt:
            messages = [{"role": "system", "content": system_prompt}] + messages

        response = await self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )

        return {
            "content": response.choices[0].message.content,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            },
            "model": self.model_name
        }

    async def _claude_chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> Dict[str, Any]:
        """Claude聊天补全"""
        # Claude使用不同的消息格式
        claude_messages = []
        for msg in messages:
            if msg["role"] == "user":
                claude_messages.append({"role": "user", "content": msg["content"]})
            elif msg["role"] == "assistant":
                claude_messages.append({"role": "assistant", "content": msg["content"]})

        response = await self.client.messages.create(
            model=self.model_name,
            messages=claude_messages,
            system=system_prompt or "",
            max_tokens=max_tokens,
            temperature=temperature,
            **kwargs
        )

        return {
            "content": response.content[0].text,
            "usage": {
                "prompt_tokens": response.usage.input_tokens,
                "completion_tokens": response.usage.output_tokens,
                "total_tokens": response.usage.input_tokens + response.usage.output_tokens
            },
            "model": self.model_name
        }

    async def _ollama_chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> Dict[str, Any]:
        """Ollama聊天补全"""
        # Ollama使用不同的消息格式
        ollama_messages = []
        if system_prompt:
            ollama_messages.append({"role": "system", "content": system_prompt})
        ollama_messages.extend(messages)

        response = await self.client.chat(
            model=self.model_name,
            messages=ollama_messages,
            options={
                "temperature": temperature,
                "num_predict": max_tokens
            }
        )

        return {
            "content": response["message"]["content"],
            "usage": {
                "prompt_tokens": response.get("prompt_eval_count", 0),
                "completion_tokens": response.get("eval_count", 0),
                "total_tokens": response.get("prompt_eval_count", 0) + response.get("eval_count", 0)
            },
            "model": self.model_name
        }

    async def _mock_chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> Dict[str, Any]:
        """模拟聊天补全"""
        # 模拟延迟
        await asyncio.sleep(0.5)

        user_message = messages[-1]["content"] if messages else ""

        # 简单的模拟响应
        mock_responses = {
            "任务": f"我理解您的任务是：{user_message}。我将为您分析和处理这个任务。",
            "分析": f"关于'{user_message}'的分析：这是一个复杂的问题，需要从多个角度进行考虑。",
            "计算": f"计算结果：针对表达式 '{user_message}' 的计算已完成。",
            "处理": f"数据处理完成：已成功处理 '{user_message}' 相关的数据。",
            "default": f"我已收到您的请求：{user_message}。正在处理中..."
        }

        response = mock_responses.get("default")
        for key, value in mock_responses.items():
            if key in user_message:
                response = value
                break

        return {
            "content": response,
            "usage": {
                "prompt_tokens": len(user_message),
                "completion_tokens": len(response),
                "total_tokens": len(user_message) + len(response)
            },
            "model": "mock-model"
        }


class AIModelManager:
    """AI模型管理器"""

    def __init__(self):
        self.clients: Dict[str, AIModelClient] = {}
        self._load_config()

    def _load_config(self):
        """加载配置"""
        from .config import AI_CONFIG

        for config_name, config in AI_CONFIG.items():
            if config.get("enabled", True):
                try:
                    client = AIModelClient(
                        model_type=AIModelType(config["type"]),
                        model_name=config["model"],
                        api_key=config.get("api_key")
                    )
                    self.clients[config_name] = client
                    logger.info(f"Loaded AI model: {config_name} ({config['model']})")
                except Exception as e:
                    logger.error(f"Failed to load AI model {config_name}: {e}")

    def get_client(self, config_name: str = "default") -> Optional[AIModelClient]:
        """获取AI客户端"""
        return self.clients.get(config_name)

    def list_available_models(self) -> List[Dict[str, Any]]:
        """列出所有可用模型"""
        return [
            {
                "name": name,
                "type": client.model_type.value,
                "model": client.model_name,
                "enabled": True
            }
            for name, client in self.clients.items()
        ]


# 创建全局AI模型管理器实例
ai_model_manager = AIModelManager()