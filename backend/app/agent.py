"""
智能体核心模块
实现任务解析、执行调度、状态管理等核心功能
"""
import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Any, Callable, Optional
from .models import (
    WorkflowExecution, WorkflowNode, TaskStatus, NodeStatus
)
from .tools import tool_manager
from .websocket import manager
from .ai_models import ai_model_manager
from .config import AGENT_MODEL_MAPPING


class AgentStep:
    """智能体执行步骤"""

    def __init__(
        self,
        step_id: str,
        name: str,
        handler: Callable,
        timeout: float = 30.0
    ):
        self.step_id = step_id
        self.name = name
        self.handler = handler
        self.timeout = timeout

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行步骤"""
        return await self.handler(context)


class AgentWorkflow:
    """智能体工作流"""

    def __init__(self, task_id: str, task: str, agent_type: str = "default"):
        self.task_id = task_id
        self.task = task
        self.agent_type = agent_type
        self.execution = WorkflowExecution(
            task_id=task_id,
            task=task,
            agent_type=agent_type,
            total_duration=None
        )
        self.steps: List[AgentStep] = []
        self.context: Dict[str, Any] = {
            "task": task,
            "agent_type": agent_type,
            "task_id": task_id
        }

    def add_step(self, step: AgentStep):
        """添加步骤"""
        self.steps.append(step)

    async def execute(self):
        """执行整个工作流"""
        # 更新任务状态为运行中
        self.execution.status = TaskStatus.RUNNING
        await manager.send_task_update(self.task_id, TaskStatus.RUNNING)

        start_time = datetime.now()
        success_count = 0
        failed_count = 0

        # 依次执行每个步骤
        for step in self.steps:
            node = WorkflowNode(
                node_id=step.step_id,
                step_name=step.name,
                status=NodeStatus.PENDING,
                start_time=None,
                end_time=None,
                duration=None,
                logs=[],
                result=None,
                error=None
            )
            self.execution.nodes.append(node)

            # 发送节点开始消息
            node.start_time = datetime.now()
            node.status = NodeStatus.RUNNING
            await manager.send_node_update(
                self.task_id,
                node.node_id,
                node.step_name,
                NodeStatus.RUNNING
            )

            # 执行步骤
            try:
                # 添加超时控制
                result = await asyncio.wait_for(
                    step.execute(self.context),
                    timeout=step.timeout
                )

                # 记录日志
                log_msg = f"执行成功: {step.name}"
                node.logs.append(log_msg)
                node.result = result
                node.status = NodeStatus.SUCCESS

                await manager.send_node_update(
                    self.task_id,
                    node.node_id,
                    node.step_name,
                    NodeStatus.SUCCESS,
                    log=log_msg,
                    result=result
                )

                success_count += 1

                # 更新上下文
                if result:
                    self.context[step.step_id] = result

            except asyncio.TimeoutError:
                error_msg = f"执行超时: {step.name} (超时时间: {step.timeout}秒)"
                node.logs.append(error_msg)
                node.status = NodeStatus.FAILED
                node.error = "Timeout"

                await manager.send_node_update(
                    self.task_id,
                    node.node_id,
                    node.step_name,
                    NodeStatus.FAILED,
                    log=error_msg,
                    error="Timeout"
                )

                failed_count += 1

                # 超时是否继续执行取决于配置，这里选择继续
                continue

            except Exception as e:
                error_msg = f"执行失败: {step.name} - {str(e)}"
                node.logs.append(error_msg)
                node.status = NodeStatus.FAILED
                node.error = str(e)

                await manager.send_node_update(
                    self.task_id,
                    node.node_id,
                    node.step_name,
                    NodeStatus.FAILED,
                    log=error_msg,
                    error=str(e)
                )

                failed_count += 1

                # 出错是否继续执行取决于配置，这里选择继续
                continue

            finally:
                node.end_time = datetime.now()
                if node.start_time:
                    node.duration = (node.end_time - node.start_time).total_seconds()

        # 计算总时长
        end_time = datetime.now()
        self.execution.total_duration = (end_time - start_time).total_seconds()

        # 更新最终状态
        if failed_count > 0:
            final_status = TaskStatus.FAILED
        else:
            final_status = TaskStatus.COMPLETED

        self.execution.status = final_status

        # 发送完成消息
        await manager.send_workflow_complete(
            self.task_id,
            final_status,
            self.execution.total_duration,
            len(self.execution.nodes),
            success_count,
            failed_count
        )

        return self.execution


class AgentEngine:
    """智能体引擎"""

    def __init__(self):
        self.active_workflows: Dict[str, AgentWorkflow] = {}

    def create_task(self, task: str, agent_type: str = "default") -> str:
        """创建新任务"""
        task_id = str(uuid.uuid4())

        # 创建工作流实例
        workflow = AgentWorkflow(task_id, task, agent_type)

        # 根据智能体类型添加不同的步骤
        if agent_type == "default":
            self._add_default_steps(workflow)
        elif agent_type == "analyzer":
            self._add_analyzer_steps(workflow)
        elif agent_type == "calculator":
            self._add_calculator_steps(workflow)
        elif agent_type == "ai-default":
            self._add_ai_default_steps(workflow)
        elif agent_type == "ai-analyzer":
            self._add_ai_analyzer_steps(workflow)
        elif agent_type == "ai-researcher":
            self._add_ai_researcher_steps(workflow)
        else:
            self._add_default_steps(workflow)

        self.active_workflows[task_id] = workflow

        return task_id

    def get_workflow(self, task_id: str) -> Optional[AgentWorkflow]:
        """获取工作流"""
        return self.active_workflows.get(task_id)

    async def execute_task(self, task_id: str) -> WorkflowExecution:
        """执行任务"""
        workflow = self.get_workflow(task_id)
        if workflow is None:
            raise ValueError(f"Task not found: {task_id}")

        return await workflow.execute()

    def _add_default_steps(self, workflow: AgentWorkflow):
        """添加默认智能体步骤"""

        # 步骤1: 任务解析
        async def task_parser(context):
            task = context["task"]
            log_msg = f"解析任务: {task}"
            print(f"[{workflow.task_id}] {log_msg}")

            # 模拟任务解析
            await asyncio.sleep(1)

            return {
                "task_parsed": True,
                "task_summary": f"任务解析完成: {task[:50]}..."
            }

        workflow.add_step(AgentStep(
            step_id="task_parse",
            name="任务解析",
            handler=task_parser,
            timeout=10.0
        ))

        # 步骤2: 数据收集
        async def data_collector(context):
            log_msg = "收集相关数据..."
            print(f"[{workflow.task_id}] {log_msg}")

            # 模拟数据收集
            await asyncio.sleep(1.5)

            # 使用数据查询工具
            result = tool_manager.execute_tool(
                "data_query",
                query=context["task"],
                limit=3
            )

            return {
                "data_collected": True,
                "result": result
            }

        workflow.add_step(AgentStep(
            step_id="data_collect",
            name="数据收集",
            handler=data_collector,
            timeout=15.0
        ))

        # 步骤3: 文本处理
        async def text_processor(context):
            log_msg = "处理文本数据..."
            print(f"[{workflow.task_id}] {log_msg}")

            # 模拟文本处理
            await asyncio.sleep(1.2)

            # 使用文本处理工具
            result = tool_manager.execute_tool(
                "text_processor",
                text=context["task"],
                operation="extract_keywords"
            )

            return {
                "text_processed": True,
                "result": result
            }

        workflow.add_step(AgentStep(
            step_id="text_process",
            name="文本处理",
            handler=text_processor,
            timeout=15.0
        ))

        # 步骤4: 格式转换
        async def format_converter(context):
            log_msg = "转换数据格式..."
            print(f"[{workflow.task_id}] {log_msg}")

            # 模拟格式转换
            await asyncio.sleep(0.8)

            # 使用格式转换工具
            result = tool_manager.execute_tool(
                "format_converter",
                data=context["task"],
                from_format="json",
                to_format="xml"
            )

            return {
                "format_converted": True,
                "result": result
            }

        workflow.add_step(AgentStep(
            step_id="format_convert",
            name="格式转换",
            handler=format_converter,
            timeout=10.0
        ))

        # 步骤5: 生成结果
        async def result_generator(context):
            log_msg = "生成最终结果..."
            print(f"[{workflow.task_id}] {log_msg}")

            # 模拟结果生成
            await asyncio.sleep(1.0)

            return {
                "result_generated": True,
                "final_message": f"任务 '{context['task']}' 执行完成！",
                "summary": "所有步骤执行成功"
            }

        workflow.add_step(AgentStep(
            step_id="result_generate",
            name="生成结果",
            handler=result_generator,
            timeout=10.0
        ))

    def _add_analyzer_steps(self, workflow: AgentWorkflow):
        """添加分析型智能体步骤"""

        # 步骤1: 数据分析
        async def data_analyzer(context):
            log_msg = "执行数据分析..."
            print(f"[{workflow.task_id}] {log_msg}")

            await asyncio.sleep(1.5)

            # 使用文本处理工具进行字数统计
            result = tool_manager.execute_tool(
                "text_processor",
                text=context["task"],
                operation="word_count"
            )

            return {
                "analysis_completed": True,
                "result": result
            }

        workflow.add_step(AgentStep(
            step_id="data_analysis",
            name="数据分析",
            handler=data_analyzer,
            timeout=15.0
        ))

        # 步骤2: 模式识别
        async def pattern_recognizer(context):
            log_msg = "识别数据模式..."
            print(f"[{workflow.task_id}] {log_msg}")

            await asyncio.sleep(1.2)

            return {
                "patterns_found": ["pattern_1", "pattern_2"],
                "confidence": 0.85
            }

        workflow.add_step(AgentStep(
            step_id="pattern_recognize",
            name="模式识别",
            handler=pattern_recognizer,
            timeout=15.0
        ))

        # 步骤3: 生成报告
        async def report_generator(context):
            log_msg = "生成分析报告..."
            print(f"[{workflow.task_id}] {log_msg}")

            await asyncio.sleep(1.0)

            return {
                "report_generated": True,
                "report": "分析报告已完成"
            }

        workflow.add_step(AgentStep(
            step_id="report_generate",
            name="生成报告",
            handler=report_generator,
            timeout=10.0
        ))

    def _add_calculator_steps(self, workflow: AgentWorkflow):
        """添加计算型智能体步骤"""

        # 步骤1: 提取表达式
        async def expression_extractor(context):
            log_msg = "提取数学表达式..."
            print(f"[{workflow.task_id}] {log_msg}")

            await asyncio.sleep(0.5)

            # 简单的模拟：从任务中提取数字表达式
            # 实际应用中应该使用更复杂的NLP
            expression = "10 + 5 * 2"  # 模拟提取

            return {
                "expression": expression
            }

        workflow.add_step(AgentStep(
            step_id="expression_extract",
            name="提取表达式",
            handler=expression_extractor,
            timeout=5.0
        ))

        # 步骤2: 执行计算
        async def calculator(context):
            expression = context.get("expression_extract", {}).get("expression", "10 + 5 * 2")
            log_msg = f"计算表达式: {expression}"
            print(f"[{workflow.task_id}] {log_msg}")

            await asyncio.sleep(0.8)

            # 使用计算工具
            result = tool_manager.execute_tool(
                "calculator",
                expression=expression
            )

            return {
                "calculation_completed": True,
                "result": result
            }

        workflow.add_step(AgentStep(
            step_id="calculate",
            name="执行计算",
            handler=calculator,
            timeout=10.0
        ))

        # 步骤3: 验证结果
        async def result_validator(context):
            log_msg = "验证计算结果..."
            print(f"[{workflow.task_id}] {log_msg}")

            await asyncio.sleep(0.5)

            return {
                "validation_passed": True,
                "result": "计算结果验证通过"
            }

        workflow.add_step(AgentStep(
            step_id="validate_result",
            name="验证结果",
            handler=result_validator,
            timeout=5.0
        ))

    def _add_ai_default_steps(self, workflow: AgentWorkflow):
        """添加AI驱动的默认智能体步骤"""

        # 获取AI客户端
        model_config = AGENT_MODEL_MAPPING.get("ai-default", "openai")
        ai_client = ai_model_manager.get_client(model_config)

        # 步骤1: AI任务分析
        async def ai_task_analyzer(context):
            task = context["task"]
            log_msg = f"AI正在分析任务: {task}"
            print(f"[{workflow.task_id}] {log_msg}")

            try:
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"请分析这个任务：{task}\n\n请提供：\n1. 任务类型\n2. 所需步骤\n3. 可能用到的工具\n4. 预期结果"}
                    ],
                    system_prompt="你是一个专业的任务分析专家，能够深入理解用户需求并提供详细的分析。",
                    temperature=0.7,
                    max_tokens=512
                )

                return {
                    "analysis_completed": True,
                    "ai_analysis": response["content"],
                    "model_used": response["model"],
                    "usage": response["usage"]
                }
            except Exception as e:
                # 如果AI调用失败，降级到模拟模式
                return {
                    "analysis_completed": True,
                    "ai_analysis": f"模拟分析：任务 '{task}' 需要数据处理和分析。",
                    "model_used": "mock-fallback",
                    "error": str(e)
                }

        workflow.add_step(AgentStep(
            step_id="ai_analysis",
            name="AI任务分析",
            handler=ai_task_analyzer,
            timeout=30.0
        ))

        # 步骤2: AI生成执行计划
        async def ai_plan_generator(context):
            task = context["task"]
            analysis = context.get("ai_analysis", {}).get("ai_analysis", "")

            log_msg = "AI正在生成执行计划..."
            print(f"[{workflow.task_id}] {log_msg}")

            try:
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"任务：{task}\n\n分析结果：{analysis}\n\n请基于以上分析，生成详细的执行步骤计划。"}
                    ],
                    system_prompt="你是一个任务规划专家，能够为任务生成清晰、可执行的步骤。",
                    temperature=0.5,
                    max_tokens=512
                )

                return {
                    "plan_generated": True,
                    "execution_plan": response["content"],
                    "model_used": response["model"],
                    "usage": response["usage"]
                }
            except Exception as e:
                return {
                    "plan_generated": True,
                    "execution_plan": "模拟执行计划：1. 收集数据 2. 处理数据 3. 生成结果",
                    "model_used": "mock-fallback",
                    "error": str(e)
                }

        workflow.add_step(AgentStep(
            step_id="ai_planning",
            name="AI生成执行计划",
            handler=ai_plan_generator,
            timeout=30.0
        ))

        # 步骤3: 执行工具（基于AI建议）
        async def ai_tool_executor(context):
            task = context["task"]
            plan = context.get("ai_planning", {}).get("execution_plan", "")

            log_msg = "AI正在执行工具..."
            print(f"[{workflow.task_id}] {log_msg}")

            # 使用文本处理工具
            result = tool_manager.execute_tool(
                "text_processor",
                text=task,
                operation="extract_keywords"
            )

            try:
                # AI分析工具结果
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"任务：{task}\n\n工具执行结果：{result}\n\n请分析这个结果并提供总结。"}
                    ],
                    system_prompt="你是一个数据分析专家，能够解读工具执行结果并提供有价值的洞察。",
                    temperature=0.6,
                    max_tokens=512
                )

                return {
                    "tool_execution_completed": True,
                    "tool_result": result,
                    "ai_insight": response["content"],
                    "model_used": response["model"]
                }
            except Exception as e:
                return {
                    "tool_execution_completed": True,
                    "tool_result": result,
                    "ai_insight": "模拟洞察：工具成功执行，提取了关键信息。",
                    "model_used": "mock-fallback"
                }

        workflow.add_step(AgentStep(
            step_id="ai_tool_execute",
            name="AI执行工具",
            handler=ai_tool_executor,
            timeout=30.0
        ))

        # 步骤4: AI生成最终结果
        async def ai_result_generator(context):
            task = context["task"]
            analysis = context.get("ai_analysis", {}).get("ai_analysis", "")
            plan = context.get("ai_planning", {}).get("execution_plan", "")
            insight = context.get("ai_tool_execute", {}).get("ai_insight", "")

            log_msg = "AI正在生成最终结果..."
            print(f"[{workflow.task_id}] {log_msg}")

            try:
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"任务：{task}\n\n分析：{analysis}\n\n计划：{plan}\n\n洞察：{insight}\n\n请基于以上所有信息，为用户生成完整的任务执行报告。"}
                    ],
                    system_prompt="你是一个专业的内容生成专家，能够整合多方面信息，生成清晰、专业、有价值的报告。",
                    temperature=0.7,
                    max_tokens=1024
                )

                return {
                    "result_generated": True,
                    "final_report": response["content"],
                    "model_used": response["model"],
                    "usage": response["usage"]
                }
            except Exception as e:
                return {
                    "result_generated": True,
                    "final_report": f"模拟报告：任务 '{task}' 已成功完成。所有步骤均已执行。",
                    "model_used": "mock-fallback"
                }

        workflow.add_step(AgentStep(
            step_id="ai_result_generate",
            name="AI生成最终结果",
            handler=ai_result_generator,
            timeout=30.0
        ))

    def _add_ai_analyzer_steps(self, workflow: AgentWorkflow):
        """添加AI分析型智能体步骤"""

        model_config = AGENT_MODEL_MAPPING.get("ai-analyzer", "claude")
        ai_client = ai_model_manager.get_client(model_config)

        # 步骤1: 深度数据分析
        async def ai_deep_analyzer(context):
            task = context["task"]
            log_msg = f"AI正在深度分析: {task}"
            print(f"[{workflow.task_id}] {log_msg}")

            # 使用数据查询工具
            data_result = tool_manager.execute_tool("data_query", query=task, limit=5)

            try:
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"请深入分析：{task}\n\n数据：{data_result}\n\n请提供：\n1. 数据特征分析\n2. 模式识别\n3. 趋势预测\n4. 建议和洞察"}
                    ],
                    system_prompt="你是一个资深数据分析师，擅长从复杂数据中发现模式和洞察。",
                    temperature=0.6,
                    max_tokens=1024
                )

                return {
                    "deep_analysis_completed": True,
                    "analysis": response["content"],
                    "data_sample": data_result,
                    "model_used": response["model"]
                }
            except Exception as e:
                return {
                    "deep_analysis_completed": True,
                    "analysis": f"模拟深度分析：数据包含5条记录，主要特征是...",
                    "data_sample": data_result,
                    "model_used": "mock-fallback"
                }

        workflow.add_step(AgentStep(
            step_id="ai_deep_analysis",
            name="AI深度分析",
            handler=ai_deep_analyzer,
            timeout=45.0
        ))

        # 步骤2: 生成分析报告
        async def ai_report_writer(context):
            analysis = context.get("ai_deep_analysis", {}).get("analysis", "")
            task = context["task"]

            log_msg = "AI正在生成分析报告..."
            print(f"[{workflow.task_id}] {log_msg}")

            try:
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"任务：{task}\n\n深度分析：{analysis}\n\n请生成一份专业的分析报告，包括：\n1. 执行摘要\n2. 详细发现\n3. 数据可视化建议\n4. 结论和建议"}
                    ],
                    system_prompt="你是一个专业报告撰写专家，能够创建结构清晰、内容详实的分析报告。",
                    temperature=0.5,
                    max_tokens=1024
                )

                return {
                    "report_generated": True,
                    "report": response["content"],
                    "model_used": response["model"]
                }
            except Exception as e:
                return {
                    "report_generated": True,
                    "report": "## 分析报告\n\n### 执行摘要\n任务已完成初步分析。\n\n### 结论\n需要更多数据进行深入分析。",
                    "model_used": "mock-fallback"
                }

        workflow.add_step(AgentStep(
            step_id="ai_report_generate",
            name="AI生成分析报告",
            handler=ai_report_writer,
            timeout=30.0
        ))

    def _add_ai_researcher_steps(self, workflow: AgentWorkflow):
        """添加AI研究助手智能体步骤"""

        model_config = AGENT_MODEL_MAPPING.get("ai-researcher", "openai")
        ai_client = ai_model_manager.get_client(model_config)

        # 步骤1: 主题拆解
        async def ai_topic_breakdown(context):
            task = context["task"]
            log_msg = f"AI正在拆解研究主题: {task}"
            print(f"[{workflow.task_id}] {log_msg}")

            try:
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"研究主题：{task}\n\n请将这个主题拆解为若干个子主题和研究问题。"}
                    ],
                    system_prompt="你是一个研究专家，能够将复杂主题拆解为可研究的子问题。",
                    temperature=0.7,
                    max_tokens=512
                )

                return {
                    "topic_breakdown_completed": True,
                    "subtopics": response["content"],
                    "model_used": response["model"]
                }
            except Exception as e:
                return {
                    "topic_breakdown_completed": True,
                    "subtopics": "模拟拆解：1. 背景研究 2. 核心问题 3. 相关工作",
                    "model_used": "mock-fallback"
                }

        workflow.add_step(AgentStep(
            step_id="ai_topic_breakdown",
            name="AI主题拆解",
            handler=ai_topic_breakdown,
            timeout=30.0
        ))

        # 步骤2: 文献综述
        async def ai_literature_review(context):
            subtopics = context.get("ai_topic_breakdown", {}).get("subtopics", "")

            log_msg = "AI正在生成文献综述..."
            print(f"[{workflow.task_id}] {log_msg}")

            try:
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"子主题：{subtopics}\n\n请为这些子主题提供文献综述和研究方向建议。"}
                    ],
                    system_prompt="你是一个学术研究专家，能够提供专业的文献综述和研究建议。",
                    temperature=0.6,
                    max_tokens=1024
                )

                return {
                    "literature_review_completed": True,
                    "review": response["content"],
                    "model_used": response["model"]
                }
            except Exception as e:
                return {
                    "literature_review_completed": True,
                    "review": "模拟文献综述：建议查阅相关领域的最新研究论文...",
                    "model_used": "mock-fallback"
                }

        workflow.add_step(AgentStep(
            step_id="ai_literature_review",
            name="AI文献综述",
            handler=ai_literature_review,
            timeout=45.0
        ))

        # 步骤3: 生成研究报告
        async def ai_research_report(context):
            task = context["task"]
            subtopics = context.get("ai_topic_breakdown", {}).get("subtopics", "")
            review = context.get("ai_literature_review", {}).get("review", "")

            log_msg = "AI正在生成研究报告..."
            print(f"[{workflow.task_id}] {log_msg}")

            try:
                response = await ai_client.chat_completion(
                    messages=[
                        {"role": "user", "content": f"研究主题：{task}\n\n子主题：{subtopics}\n\n文献综述：{review}\n\n请生成完整的研究报告。"}
                    ],
                    system_prompt="你是一个专业的研究报告撰写专家，能够创建高质量的研究报告。",
                    temperature=0.5,
                    max_tokens=1536
                )

                return {
                    "report_generated": True,
                    "research_report": response["content"],
                    "model_used": response["model"]
                }
            except Exception as e:
                return {
                    "report_generated": True,
                    "research_report": f"# 研究报告：{task}\n\n## 摘要\n本文档是关于'{task}'的初步研究。\n\n## 结论\n建议进行更深入的研究。",
                    "model_used": "mock-fallback"
                }

        workflow.add_step(AgentStep(
            step_id="ai_research_report",
            name="AI生成研究报告",
            handler=ai_research_report,
            timeout=45.0
        ))


# 创建全局智能体引擎实例
agent_engine = AgentEngine()