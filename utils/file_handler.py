import os
import hashlib
from .logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader

def get_file_md5_hex(file_path:str):         #计算文件MD5，用来标记文件唯一ID，判断文件有没有改动（文件没变MD5不变，改了MD5就变）

    #检查文件是否存在
    if not os.path.exists(file_path):
        logger.error(f"File {file_path} does not exist")
        return 

    #检查是否为文件
    if not os.path.isfile(file_path):               #os.path.isfile()判断给定路径，是不是一个普通文件
        logger.error(f"{file_path} is not a file")
        return

    md5_obj = hashlib.md5()             

    chunk_size = 4096

    try:
        with open(file_path, 'rb') as f:    #通过 f这个文件通道（句柄），以二进制只读(rb)模式打开file_path指定的文件，进行函数体的操作
                                            #当代码跑出这个with的缩进范围之后，自动关闭文件、释放这个通道
            
            while chunk := f.read(chunk_size):
                # =普通赋值：a=10，只赋值，不返回值
                # := 海象赋值：赋值并把这个值交给 while 做判断，如果为空就结束循环
                md5_obj.update(chunk)

                """
                chunk = f.read(chunk_size)
                while chunk:
                    md5_obj.update(chunk)
                    chunk = f.read(chunk_size)
                """

            md5_hex = md5_obj.hexdigest()       #把md5内部的二进制摘要，转换成32个十六进制字符的字符串（就是我们平时看到的 MD5），赋值给 md5_hex
            return md5_hex
                
    except Exception as e:
        logger.error(f"计算文件{file_path}的MD5值时发生错误，{str(e)}")
        return None
  
def listdir_with_allowed_type(path, allowed_type:tuple[str]):           #遍历文件夹，筛选指定后缀的文件（.pdf/.txt）

    files =[]

    if not os.path.exists(path):
        logger.error(f"Path {path} does not exist")
        return files
    for f in os.listdir(path):              #拿到这个文件夹下面所有子文件、子文件夹的名字
        if f.endswith(allowed_type):           #.endswith()判断字符串是否以指定后缀结尾，如果是，则返回 True，否则返回 False
            files.append(os.path.join(path,f))

    return tuple(files)                 #把文件列表转换成元组，元组不可变，更安全
    

def pdf_loader(file_path:str,password=None)->list[Document]:              #langchain 加载 PDF，返回 Document 列表
    return PyPDFLoader(file_path,password).load()
    

def text_loader(file_path:str)->list[Document]:                     #langchain 加载 txt 文本，返回 Document 列表
    return TextLoader(file_path,encoding='utf-8').load()
   