import sys
from pathlib import Path
# 找到【项目根目录】，也就是 Agent智能体项目 这一层
sys.path.insert(0, str(Path(__file__).parent.parent))


from langchain.agents import create_agent
from langchain_core.messages import AIMessage
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3
from agent.tools.middleware import monitor_tool,log_before_model,report_prompt_swtich
from model.factory import chat_model
from utils.prompt_loader import load_system_prompt
from utils.path_tool import get_abs_path
from utils.logger_handler import logger
from agent.tools.agent_tools import (search_manual,search_spec,enter_compare_mode)


class ReactAgent:
    def __init__(self):
        # 连接到SQLite数据库文件，用于存储检查点信息
        #SQLite要求同一个连接只能被创建它的那个线程使用,check_same_thread=False，允许跨线程使用连接
        self.conn = sqlite3.connect(get_abs_path("checkpoint.sqlite"), check_same_thread=False)
        # 初始化检查点保存器，用于保存和恢复代理的状态
        self.checkpointer = SqliteSaver(self.conn)
        # 创建代理实例，配置模型、系统提示、工具、中间件和检查点
        self.agent = create_agent(
            # 指定使用的模型为chat_model
            model=chat_model,
            # 加载系统提示信息
            system_prompt= load_system_prompt(),
            # 配置工具列表
            tools=[search_manual,search_spec,enter_compare_mode ],
            # 配置中间件，用于工具监控、模型调用前日志记录和提示切换等功能
            middleware= [monitor_tool,log_before_model,report_prompt_swtich],
            # 设置检查点保存器，用于状态持久化
            checkpointer=self.checkpointer
            
        )

    def execute_stream(self,query: str, thread_id:str):
        print("=====开始执行，用户提问：", query)
        input_dict = {
            "messages":[
                {
                    "role": "user","content": query
                }
            ]
        }

        tool_call_count = 0
        MAX_TOOL = 5
        seen_ids = set()    # 用于记录已经处理过的消息ID，避免重复处理

       
        for chunk in self.agent.stream(input_dict,stream_mode="values",context={"report": False},
                                       config={"configurable":{"thread_id":thread_id}}):
            if "messages" not in chunk:
                continue
            latest_message = chunk["messages"][-1]

            # 仅输出 AI 生成内容：跳过用户消息、工具返回的原始结果等
            if not isinstance(latest_message, AIMessage):
                continue

            # 避免重复处理消息
            if latest_message.id in seen_ids:
                continue
            seen_ids.add(latest_message.id)

            if hasattr(latest_message, "tool_calls") and latest_message.tool_calls:
                tool_call_count += 1
                logger.info(f"[工具计数] 第 {tool_call_count} 次工具调用")
                if tool_call_count >= MAX_TOOL:
                    logger.warning("[强制终止] 工具调用次数已达上限，停止调用工具，生成报告")
                    break

            if hasattr(latest_message, "content"):
                text = latest_message.content.strip()
                if text:
                   
                    yield text + "\n"


if __name__ == "__main__":
    agent = ReactAgent()
    
    for chunk in agent.execute_stream("给我生成我的使用报告","cli-test"):
        print(chunk,end="",flush=True)