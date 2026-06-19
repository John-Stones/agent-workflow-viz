"""
智能体工具集合
提供可被智能体调用的基础工具
"""
import re
import json
from typing import Dict, Any, List, Optional
from datetime import datetime


class BaseTool:
    """工具基类"""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行工具"""
        raise NotImplementedError

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "description": self.description
        }


class TextProcessorTool(BaseTool):
    """文本处理工具"""

    def __init__(self):
        super().__init__(
            name="text_processor",
            description="文本处理工具，支持字数统计、关键词提取、格式化等"
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行文本处理"""
        text = kwargs.get("text", "")
        operation = kwargs.get("operation", "")

        try:
            if operation == "word_count":
                result = len(text.split())
            elif operation == "char_count":
                result = len(text)
            elif operation == "extract_keywords":
                # 简单的关键词提取（实际可使用更复杂的算法）
                words = re.findall(r'\b\w+\b', text.lower())
                word_freq = {}
                for word in words:
                    if len(word) > 3:  # 过滤短词
                        word_freq[word] = word_freq.get(word, 0) + 1
                result = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
            elif operation == "format_json":
                try:
                    data = json.loads(text)
                    result = json.dumps(data, indent=2, ensure_ascii=False)
                except json.JSONDecodeError:
                    result = "Invalid JSON format"
            else:
                result = f"Unknown operation: {operation}"

            return {
                "success": True,
                "operation": operation,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


class DataQueryTool(BaseTool):
    """数据查询工具（模拟）"""

    def __init__(self):
        super().__init__(
            name="data_query",
            description="模拟数据查询工具，返回模拟的查询结果"
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行数据查询"""
        query = kwargs.get("query", "")
        limit = kwargs.get("limit", 5)

        try:
            # 模拟查询结果
            mock_data = [
                {
                    "id": i + 1,
                    "title": f"Result {i + 1}",
                    "content": f"Content for result {i + 1}",
                    "score": round(0.9 - i * 0.1, 2),
                    "timestamp": datetime.now().isoformat()
                }
                for i in range(limit)
            ]

            return {
                "success": True,
                "query": query,
                "count": len(mock_data),
                "results": mock_data,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


class FormatConverterTool(BaseTool):
    """格式转换工具"""

    def __init__(self):
        super().__init__(
            name="format_converter",
            description="格式转换工具，支持JSON、XML、CSV等格式转换"
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行格式转换"""
        data = kwargs.get("data", "")
        from_format = kwargs.get("from_format", "")
        to_format = kwargs.get("to_format", "")

        try:
            # 简化的格式转换逻辑
            if from_format == "json" and to_format == "xml":
                result = f"<root><data>{data}</data></root>"
            elif from_format == "json" and to_format == "csv":
                if isinstance(data, list):
                    headers = ",".join(data[0].keys()) if data and isinstance(data[0], dict) else "data"
                    rows = "\n".join([",".join(str(v) for v in row.values()) for row in data if isinstance(row, dict)])
                    result = f"{headers}\n{rows}"
                else:
                    result = str(data)
            else:
                result = f"Conversion from {from_format} to {to_format} not implemented"

            return {
                "success": True,
                "from_format": from_format,
                "to_format": to_format,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


class CalculatorTool(BaseTool):
    """计算工具"""

    def __init__(self):
        super().__init__(
            name="calculator",
            description="基础计算工具，支持加减乘除等运算"
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行计算"""
        expression = kwargs.get("expression", "")

        try:
            # 安全的数学表达式求值
            allowed_chars = set('0123456789+-*/(). ')
            if not all(c in allowed_chars for c in expression):
                raise ValueError("Invalid characters in expression")

            result = eval(expression)

            return {
                "success": True,
                "expression": expression,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


# ==================== 工具管理器 ====================

class ToolManager:
    """工具管理器"""

    def __init__(self):
        self.tools: Dict[str, BaseTool] = {}

    def register_tool(self, tool: BaseTool):
        """注册工具"""
        self.tools[tool.name] = tool

    def get_tool(self, name: str) -> Optional[BaseTool]:
        """获取工具"""
        return self.tools.get(name)

    def list_tools(self) -> List[Dict[str, Any]]:
        """列出所有工具"""
        return [tool.to_dict() for tool in self.tools.values()]

    def execute_tool(self, name: str, **kwargs) -> Dict[str, Any]:
        """执行工具"""
        tool = self.get_tool(name)
        if tool is None:
            return {
                "success": False,
                "error": f"Tool '{name}' not found",
                "timestamp": datetime.now().isoformat()
            }
        return tool.execute(**kwargs)


# 创建全局工具管理器实例
tool_manager = ToolManager()
tool_manager.register_tool(TextProcessorTool())
tool_manager.register_tool(DataQueryTool())
tool_manager.register_tool(FormatConverterTool())
tool_manager.register_tool(CalculatorTool())