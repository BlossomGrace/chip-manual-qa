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
       #self.retriever = self.vector_store.get_retriever()
       self.prompt_text = load_rag_prompt()
       self.prompt_templete = PromptTemplate.from_template(self.prompt_text)
       self.model = chat_model
       self.chain = self._init_chain()

    def _init_chain(self):
        chain = self.prompt_templete | self.model | StrOutputParser()
        return chain

   
    def retriever_docs(self,query: str, doc_name:str = "") -> list[Document]:
        return self.vector_store.search_text(query,doc=doc_name)
    def _format_context(self,docs,max_page_chars:int = 2500)->str:
        """按 (手册, 页码) 去重后整页拼回：避免 500 字切分把关键句劈成两半"""
        blocks,seen = [], set()
        for d in docs:
            md = d.metadata or {}
            key = (md.get("doc_name","未知手册"),md.get("page","?"))
            if key in seen:
                continue
            seen.add(key)
            got = self.vector_store.vector_store.get(
                where={"$and":[{"doc_name":key[0]},{"page":key[1]}]}
            )
            text = "\n".join(got["documents"]) if got and got.get("documents") else d.page_content
            blocks.append((key[0],key[1],text[:max_page_chars]))
        return "\n".join(f"【参考资料{i} | {dn} 第{pg}页】\n{txt}\n"
                         for i,(dn,pg,txt) in enumerate(blocks,1))
          
    def rag_summarize(self, query: str,doc:str ="") -> str:
        docs = self.retriever_docs(query,doc_name = doc)
        return self.chain.invoke(
            {
                "input": query,
                "context": self._format_context(docs)

            }
        )

        
    def rag_search_tables(self,query: str, doc:str ="") -> str:
        """只检索表格块，返回模型总结"""
        docs = self.vector_store.search_tables(query,doc = doc)
        
        return self.chain.invoke(
            {
                "input": query, 
                "context": self._format_context(docs)
            }
        )
    
if __name__ == '__main__':
    rag = RagSummarizeService()
    print(rag.rag_summarize("STM32F103 的工作电压范围是多少？"))

    
