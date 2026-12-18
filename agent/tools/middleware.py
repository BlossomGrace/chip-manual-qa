import sys
from pathlib import Path
# 找到【项目根目录】，也就是 Agent智能体项目 这一层
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from typing import Callable
from langchain.agents.middleware import AgentState, ModelRequest, Runtime, before_model, dynamic_prompt
from langchain.agents.middleware import wrap_tool_call
from langchain.tools.tool_node import ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.types import Command
from utils.logger_handler import logger
from utils.prompt_loader import load_report_prompt, load_system_prompt


@wrap_tool_call
def monitor_tool(
    request: ToolCallRequest,
    handle: Callable[[ToolMessage], ToolMessage | Command],
)-> ToolMessage | Command:
    logger.info(f"[tool_monitor]执行工具: {request.tool_call['name']}")
    logger.info(f"[tool_monitor]工具参数: {request.tool_call['args']}")

    try:
        response = handle(request)
        logger.info(f"[tool_monitor]工具{request.tool_call['name']}执行成功")

        if request.tool_call['name'] == "enter_compare_mode":
            if request.runtime.context is not None:
                request.runtime.context["report"] = True

        return response
    except Exception as e:
        logger.error(f"{request.tool_call['name']}执行失败, 错误信息:{str(e)}")
        raise e

@before_model
def log_before_model(
    state:AgentState,       #整个Agent智能体中的状态记录
    runtime:Runtime,        #记录了整个执行过程中的上下文信息
):
    logger.info(f"[log_before_model]即将调用模型，带有{len(state['messages'])}条消息")

    logger.debug(f"[log_before_model] {type(state['messages'][-1]).__name__} | {state['messages'][-1].content}")

    return None

@dynamic_prompt         #每一次在生成提示词之前，调用此函数
def report_prompt_swtich(request:ModelRequest):             #动态切换提示词
    ctx = request.runtime.context or {}
    is_report = bool(ctx.get("report", False))

    if is_report:
       
        return load_report_prompt()

    return load_system_prompt()