#解决模块导入（import）找不到包的问题
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import os
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


from utils.config_handler import chroma_conf
from utils.logger_handler import logger
from utils.path_tool import get_abs_path
from utils.file_handler import text_loader,listdir_with_allowed_type,get_file_md5_hex
from utils.manual_loader import load_manual
from model.factory import embed_model

# 型号关键字 → 手册文件名（必须与 Chroma 中 doc_name 完全一致，含空格）
DOC_FILES = {
    "STM32F103": ["STM32F103x8B_DS_CH_V10.pdf"],
    "GD32F450": ["GD32F450xx_Datasheet_Rev2.2.pdf"],
    "GD32F4xx": ["GD32F4xx_yonghushouce_Rev2.6.pdf"],
    "STC90C51": ["STC90C51 52RC-RD _GUIDE-CHINESE.pdf"],
}

def _doc_filter(doc_name:str):
    """型号关键字 → Chroma where 条件；空串或未知型号返回 None（不过滤）"""
    files = DOC_FILES.get((doc_name or "").strip())
    return {"doc_name":{"$in":files}} if files  else None

class VectorStoreService:           #专门管理向量库：初始化 Chroma、加载文档、切分文本、检索。
                                    #把所有和向量库相关的功能打包在一起，方便后面调用。
    def __init__(self):
        self.vector_store = Chroma(
            collection_name=chroma_conf["collection_name"],
            embedding_function=embed_model,
            persist_directory=get_abs_path(chroma_conf["persist_directory"]),
        )

        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf["chunk_size"], 
            chunk_overlap=chroma_conf["chunk_overlap"],
            separators=chroma_conf["separators"],
            length_function=len
            )

    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs= {"k":chroma_conf["k"]})

    def search_text(self,query:str, doc:str = "",k:int | None = None):
        """正文检索，可按型号限定手册"""
        return self.vector_store.similarity_search(query,k=k or chroma_conf["k"],filter=_doc_filter(doc))
    
    def search_tables(self,query:str,doc:str = "", k:int | None = None):
        """只检索表格块（metadata.type=table），可按型号限定手册"""
        flt = {"type":"table"}
        extra = _doc_filter(doc)
        if extra:
            flt = {"$and":[flt,extra]}
        return self.vector_store.similarity_search(query,k=k or chroma_conf["k"],filter=flt)
    
      
    
    def load_document(self):

        def check_md5_hex(md5_for_check:str):
            if not os.path.exists(get_abs_path(chroma_conf["md5_hex_store"])):
                open(get_abs_path(chroma_conf["md5_hex_store"]),"w",encoding="utf-8").close()
                return False
            
            with open(get_abs_path(chroma_conf["md5_hex_store"]),"r",encoding="utf-8") as f:
                for line in f.readlines():
                    line=line.strip() 
                    if line == md5_for_check:
                        return True
                return False
        def save_md5_hex(md5_for_check:str):  # 定义一个函数，用于保存MD5哈希值，参数为字符串类型的MD5值
            # 使用with语句打开文件，以追加模式打开，并指定编码为UTF-8
            with open(get_abs_path(chroma_conf["md5_hex_store"]),"a",encoding="utf-8") as f:
                f.write(md5_for_check + "\n") 

        def get_file_documents(read_path:str):
            if read_path.endswith(".txt"):
                return text_loader(read_path)

            if read_path.endswith(".pdf"):
                return load_manual(read_path)


            return []

        allowed_files_path: list[str] = listdir_with_allowed_type(
            get_abs_path(chroma_conf["data_path"]),
            tuple(chroma_conf["allow_knowledge_file_type"])
        )

        for path in allowed_files_path:

            md5_hex = get_file_md5_hex(path)

            if check_md5_hex(md5_hex):
                logger.info(f"[加载知识库]{path} 已存在，跳过")
                continue
            
            try:
                documents:list[Document] = get_file_documents(path)

                if not documents:
                    logger.warning(f"[加载知识库]{path} 文件内容为空，跳过")
                    continue

                table_docs = [d for d in documents if d.metadata.get("type") == "table"]
                text_docs  = [d for d in documents if d.metadata.get("type") != "table"]
                split_text = self.spliter.split_documents(text_docs) if text_docs else []
                split_document = split_text + table_docs

                if not split_document:
                    logger.warning(f"[加载知识库]{path} 分割后内容为空，跳过")
                    continue
                
                batch_size = 20
                
                for i in range(0, len(split_document), batch_size):
                    batch_docs = split_document[i:i + batch_size]
                    # 取出文本
                    texts = [doc.page_content for doc in batch_docs]
                    # 手动调用embedding，这里texts长度一定≤20
                    embeds = embed_model.embed_documents(texts)
                    # 手动添加文档+向量
                    self.vector_store.add_documents(documents=batch_docs, embeddings=embeds)


                save_md5_hex(md5_hex)

                logger.info(f"[加载知识库]{path} 加载完成")

            except Exception as e:

                logger.error(f"[加载知识库]{path} 加载失败，错误信息：{e}",exc_info=True)
                continue


if __name__ == "__main__":
    
   
    vs = VectorStoreService()

    vs.load_document()

    retriever = vs.get_retriever()

    res = retriever.invoke("STM32F103 工作电压")


    for i in res:
        print(i.page_content)
        print("-"*20)


                            