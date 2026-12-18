"""
为整个工程提供统一的绝对路径
"""

import os

def get_project_root():
    """ 1. __file__：Python 内置变量，代表当前这个 .py 文件
        2. os.path.abspath(__file__)：拿到这个 py 文件完整绝对路径，
        3. os.path.dirname(current_file)：取路径里【去掉文件名】的部分  
        4. 再来一次 os.path.dirname()：再往上退一层 → D:/xxx/project，这就是项目根目录
        一句话：文件在 src 里，取两次 dirname，跳出 src，拿到项目根路径 """
    
    # 获取当前文件的绝对路径
    current_file = os.path.abspath(__file__)

    #获取当前文件所在目录
    current_dir = os.path.dirname(current_file)

    #获取项目根目录
    project_root = os.path.dirname(current_dir)

    return project_root

def get_abs_path(relative_path):
    """ relative_path：你传入的相对路径字符串，比如 config/config.json、data/xxx.csv
    os.path.join(a,b)：安全拼接路径（自动适配 Windows / Linux 斜杠，不会自己写错 / 和 \）
    作用：以项目根目录为起点，拼接你给的相对地址，返回完整绝对路径 """
    
    #传递相对路径，返回绝对路径

    return os.path.join(get_project_root(), relative_path)

if __name__ == '__main__':
    print(get_abs_path("config/config.txt"))