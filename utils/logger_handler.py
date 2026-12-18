import os
import logging
from .path_tool import get_abs_path
from datetime import datetime

#获取日志路径
log_path = get_abs_path('logs')

#确保日志目录存在
os.makedirs(log_path,exist_ok=True)

#日志配置
DEFAULT_LOGGING_CONFIG = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
)

def get_logger(
        name : str = 'agent',
        console_level : int = logging.INFO,
        file_level:int = logging.DEBUG,
        log_file :str = None
        )->logging.Logger:

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger
    
    #控制台日志
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(DEFAULT_LOGGING_CONFIG)
    logger.addHandler(console_handler)

    #文件日志
    if not log_file :
        log_file = os.path.join(log_path,f'{name}_{datetime.now().strftime("%Y%m%d")}.log')
    
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(file_level)
    file_handler.setFormatter(DEFAULT_LOGGING_CONFIG)
    logger.addHandler(file_handler)

    return logger

logger = get_logger()

if __name__ == '__main__':
    logger.info('测试日志')
    logger.error('错误日志')
    logger.debug('测试日志')
    logger.warning('警告日志')
    

