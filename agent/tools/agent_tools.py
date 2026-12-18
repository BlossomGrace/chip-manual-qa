import sys
from pathlib import Path
# 找到【项目根目录】，也就是 Agent智能体项目 这一层
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


import sys 
from langchain_core.tools import tool
from rag.rag_service import RagSummarizeService
from utils.logger_handler import logger

rag = RagSummarizeService()

@tool(description=(
    "检索芯片/元器件手册的正文内容，包括功能描述、引脚说明、工作模式、"
    "时钟配置、通信接口说明等。适合回答原理性、流程性问题。"
    "入参是用户的自然语言问题，例如'STM32F103 的 GPIO 有几种工作模式'。"
))
def search_manual(query:str):
    return rag.rag_summarize(query)

@tool(description=(
    "检索芯片/元器件手册中的参数表格，包括电气特性、工作电压、工作温度、"
    "最高主频、Flash/SRAM 容量、引脚定义表等。适合回答具体数值类问题。"
    "入参是用户的问题或'型号+参数名'，例如'STM32F103C8 的 Flash 多大'。"
))
def search_spec(query:str):
    logger.info(f"[search_spec]参数表格检索：{query}")
    return rag.rag_search_tables(query)

@tool(description=(
    "无入参。调用后系统切换到「型号对比/选型建议」模式，"
    "自动使用对比专用提示词，输出结构化对比表。"
    "当用户要求对比两个及以上型号、或询问选型建议时调用。"
))
def enter_compare_mode()->str:
    return "已进入对比模式"