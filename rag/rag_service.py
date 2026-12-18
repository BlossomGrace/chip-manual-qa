"""
总结服务类：用户提问，搜索参考资料，将提问和参考资料提交给模型，让模型总结回复
"""
import sys
from pathlib import Path
# 找到【项目根目录】，也就是 Agent智能体项目 这一层
sys.path.insert(0, str(Path(__file__).parent.parent))


from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from rag.vector_store import VectorStoreService
from utils.prompt_loader import load_rag_prompt
from langchain_core.prompts import PromptTemplate
from model.factory import chat_model


class RagSummarizeService:
    def __init__(self):
       self.vector_store = VectorStoreService()
       self.retriever = self.vector_store.get_retriever()
       self.prompt_text = load_rag_prompt()
       self.prompt_templete = PromptTemplate.from_template(self.prompt_text)
       self.model = chat_model
       self.chain = self._init_chain()

    def _init_chain(self):
        chain = self.prompt_templete | self.model | StrOutputParser()
        return chain

   
    def retriever_docs(self,query: str) -> list[Document]:
        return self.retriever.invoke(query)
    def rag_summarize(self, query: str) -> str:
        context_docs = self.retriever_docs(query)

        context = ""
        counter = 0
        
        for doc in context_docs:
            counter += 1
            context += f"【参考资料{counter}】：{doc.page_content} | 参考元数据：{doc.metadata}\n"

        return self.chain.invoke(
            {
                "input": query,
                "context": context
            }
        )
    def rag_search_tables(self,query: str) -> str:
        """只检索表格块，返回模型总结"""
        docs = self.vector_store.search_tables(query)
        context = ""
        for counter,doc in enumerate(docs,1):
            context += f"【参考资料{counter}】：{doc.page_content} | 参考元数据：{doc.metadata}\n"
        return self.chain.invoke({"input": query, "context": context})
    
if __name__ == '__main__':
    rag = RagSummarizeService()
    print(rag.rag_summarize("STM32F103 的工作电压范围是多少？"))

    
