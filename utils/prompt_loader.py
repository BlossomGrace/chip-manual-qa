from .config_handler import prompt_conf
from .logger_handler import logger
from .path_tool import get_abs_path

  #读取系统提示词 txt 文件的内容，把文本返回出来。
def load_system_prompt():
    try:
        system_prompt_path = get_abs_path(prompt_conf['main_prompt_path'])
    except KeyError as e:
        logger.error(f"[load_system_prompt]在yaml配置文件中未找到")
        raise e

    try:
        return open(system_prompt_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f"[load_system_prompt]读取system_prompt文件失败，错误信息：{str(e)}")
        raise e

def load_rag_prompt():
    try:
        rag_prompt_path = get_abs_path(prompt_conf['rag_summarize_prompt_path'])
    except KeyError as e:
        logger.error(f"[load_rag_prompt]在yaml配置文件中未找到{e.args[0]}")
        raise e

    try:
        return open(rag_prompt_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f"[load_rag_prompt]读取RAG总结提示词出错，错误信息：{str(e)}")
        raise e

def load_report_prompt():
    try:
        report_prompt_path = get_abs_path(prompt_conf['report_prompt_path'])
    except KeyError as e:
        logger.error(f"[load_report_prompt]在yaml配置文件中未找到{e.args[0]}")
        raise e

    try:
        return open(report_prompt_path, 'r', encoding='utf-8').read()
    except Exception as e:
        logger.error(f"[load_report_prompt]读取文件失败，错误信息：{str(e)}")
        raise e

if __name__ == '__main__':
    print(load_system_prompt())
   