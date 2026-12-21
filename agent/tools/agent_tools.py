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
    "检索芯片/元器件手册的正文内容，包括功能描述、引脚说明、工作模式、时钟配置、通信接口说明等。"
    "适合回答原理性、流程性问题。"
    "特别注意:主频、最高时钟频率、系统时钟这类规格，在英文数据手册的General description正文里，必须用本工具查，search_spec查不到。"
    "doc 参数用于限定手册，可取值：STM32F103、GD32F450、GD32F4xx、STC90C51；不确定就留空查全部手册。"
    "问 GD32F450 的外设、寄存器、时钟树、工作模式时传 GD32F4xx（用户手册）。"
))
def search_manual(query:str,doc:str = ""):
    logger.info(f"[search_manual]正文检索：{query} doc={doc or '全部手册'}")
    return rag.rag_summarize(query,doc = doc)

@tool(description=(
    "检索芯片/元器件手册中的参数表格，适用于工作电压、工作温度、Flash/SRAM 容量、引脚定义、"
    "封装尺寸、时序参数等以表格形式给出的数值。"
    "注意：本工具只查表格块，查不到正文里的描述性规格。"
    "doc 参数用于限定手册，可取值：STM32F103、GD32F450、GD32F4xx、STC90C51；不确定就留空查全部手册。"
     ))
def search_spec(query:str,doc:str = ""):
    logger.info(f"[search_spec]参数表格检索：{query}")
    return rag.rag_search_tables(query,doc = doc)

@tool(description=(
    "无入参。调用后系统切换到「型号对比/选型建议」模式，"
    "自动使用对比专用提示词，输出结构化对比表。"
    "当用户要求对比两个及以上型号、或询问选型建议时调用。"
))
def enter_compare_mode()->str:
    return "已进入对比模式"