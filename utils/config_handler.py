import yaml
from .path_tool import get_abs_path

def load_rag_config(config_path ='config/rag.yml' ,encoding='utf-8'):
    with open(get_abs_path(config_path), 'r',encoding='utf-8') as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_prompt_config(config_path ='config/prompts.yml' ,encoding='utf-8'):
    with open(get_abs_path(config_path), 'r',encoding='utf-8') as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_agent_config(config_path ='config/agent.yml' ,encoding='utf-8'):
    with open(get_abs_path(config_path), 'r',encoding='utf-8') as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_chroma_config(config_path ='config/chroma.yml' ,encoding='utf-8'):
    with open(get_abs_path(config_path), 'r',encoding='utf-8') as f:
        return yaml.load(f, Loader=yaml.FullLoader)


rag_conf = load_rag_config()
prompt_conf = load_prompt_config()
agent_conf = load_agent_config()
chroma_conf = load_chroma_config()

if __name__ == '__main__':
    print(rag_conf['chat_model_name'])
    