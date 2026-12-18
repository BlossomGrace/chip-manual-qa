"""
模型工厂类，统一管理「对话大模型」和「向量 Embedding 模型」的创建，
以后想换模型，只改这一处，上游向量库、检索代码不用动。
"""

#解决模块导入（import）找不到包的问题
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import os
from abc import ABC, abstractmethod
from typing import Optional, Union
from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from utils.config_handler import rag_conf


class BaseModelFactory(ABC):
    @abstractmethod
    def generator(self) -> Optional[Union[Embeddings, BaseChatModel]]:
        pass


class ChatModelFactory(BaseModelFactory):
    def generator(self) -> Optional[Union[Embeddings, BaseChatModel]]:
        model_name = rag_conf["chat_model_name"]
        # qwen4-max 使用OpenAI兼容接口
        if model_name == "qwen4-max":
            return ChatOpenAI(
                model=model_name,
                openai_api_key=os.getenv("DASHSCOPE_API_KEY"),
                openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
                temperature=0.1
            )
        else:
            # 老模型继续用 ChatTongyi
            return ChatTongyi(model=model_name)


class EmbeddingFactory(BaseModelFactory):
    def generator(self) -> Optional[Union[Embeddings, BaseChatModel]]:
        # qwen3.7-text-embedding 直接用原生DashScopeEmbeddings，不要OpenAIEmbeddings！
        model_name = rag_conf["embedding_model_name"]
        if model_name == "BAAI/bge-m3":
            return OpenAIEmbeddings(
                model=model_name,
                openai_api_key=os.getenv("SILICONFLOW_API_KEY"),
                openai_api_base="https://api.siliconflow.cn/v1",
                check_embedding_ctx_length=False,
            )
        return DashScopeEmbeddings(model=model_name)


chat_model = ChatModelFactory().generator()
embed_model = EmbeddingFactory().generator()
