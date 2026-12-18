"""手册加载器：保留页码 + 表格转 Markdown"""

import os
import re
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).parent.parent))
import pdfplumber
from langchain_core.documents import Document
from utils.logger_handler import logger

def _clean_cell(cell)->str:
    """单元格内容清洗：去除换行符，合并连续空格，去除首尾空格"""
    if cell is None:
        return ""
    s=str(cell).replace("\r"," ").replace("\n"," ")
    return re.sub(r"\s+", " ", s).strip()

def _table_to_md(table)->str:
    """二维列表-> Markdown 表格,自动剔除全空行列"""
    if not table:
        return ""
    rows = [[_clean_cell(cell) for cell in row] for row in table]
    width = max(len(r)for r in rows)
    rows = [r+[""]*(width-len(r))for r in rows]
    keep = [i for i in range(width) if any (r[i] for r in rows)]
    if not keep:
        return ""
    rows = [[r[i] for i in keep] for r in rows]
    rows = [r for r in rows if any(r)]
    if len(rows) < 2:
        return ""
    header,body = rows[0],rows[1:]
    lines = ["| "+" | ".join(header)+" |",
             "| "+" | ".join(["---"]*len(header))+" |"]
    
    for r in body:
        lines.append("| "+" | ".join(r)+" |")
    return "\n".join(lines)

def load_manual(path:str)->list[Document]:
    """加载一份手册：每页一个正文块，每张表一个表格块，全部带页码"""
    doc_name = os.path.basename(path)
    docs:list[Document] = []
    with pdfplumber.open(path) as pdf:
        total = len(pdf.pages)
        for page in pdf.pages:
            pno = page.page_number
            text = (page.extract_text() or "").strip()
            if text:
                docs.append(Document(page_content=text,
                                     metadata={
                                         "source":path,"doc_name":doc_name,"page":pno,"type":"text"}))
            for ti,table in enumerate(page.extract_tables() or [],1):
                md = _table_to_md(table)
                if md:
                    docs.append(Document(page_content=f"【{doc_name}第{pno}页 表{ti}】\n{md}",
                                         metadata={
                                             "source":path,"doc_name":doc_name,"page":pno,"type":"table"}
                                             ))
    logger.info(f"[手册加载]{doc_name} {total}页 ->{len(docs)}块")
    return docs

if __name__ == "__main__":
    p = r"D:\Python\Python学习\RAG\Agent智能体项目2\data\manuals\STM32F103x8B_DS_CH_V10.pdf"
    ds = load_manual(p)
    texts = [d for d in ds if d.metadata["type"]=="text"]
    tables = [d for d in ds if d.metadata["type"]=="table"]
    print (f"总块数：{len(ds)}，文本块：{len(texts)}，表格块：{len(tables)}")
    if tables:
        print (f"\n--- 第一个表格块---")
        print(tables[0].metadata)
        print(tables[0].page_content)
        

