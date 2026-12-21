# 芯片手册智能问答助手

基于 LangChain 1.x + Chroma + Streamlit 的 RAG 智能体，面向嵌入式场景：把 STM32 / GD32 / STC 的芯片手册变成可对话的知识库，支持参数查询、原理问答和多型号对比选型。

## 解决什么问题

查芯片参数时，工程师要在几百页 PDF 里翻表格、对封装、比外设数量。一份 GD32F4xx 用户手册就有 1019 页，STM32F103 数据手册 62 页，四份手册总共 1534 页。

本项目把这 4 份手册解析入库，用自然语言直接提问，回答里带页码出处，可回溯核对原文。

## 功能

- **参数查询**：工作电压、最高主频、Flash / SRAM 容量、工作温度、封装尺寸
- **原理问答**：GPIO 工作模式、时钟配置、通信接口说明、寄存器位定义
- **型号对比**：自动切换对比模式，输出带页码的结构化对比表并给出选型建议
- **出处可查**：每个数值标注「出自《XX 手册》第 X 页」
- **跨会话记忆**：基于 SqliteSaver 持久化对话状态，进程重启后上下文不丢失

## 技术架构

```
用户提问
   ↓
Streamlit 前端（app.py）
   ↓
LangChain create_agent（ReAct 循环）
   ├── search_spec        表格检索：电气特性、引脚定义
   ├── search_manual      正文检索：功能描述、配置流程
   └── enter_compare_mode 切换对比模式
   ↓
RagSummarizeService → Chroma 向量库（4960 条向量）
   ↓
qwen4-max 生成回答（带页码引用）
```

**核心模块**

| 模块 | 职责 |
|---|---|
| `utils/manual_loader.py` | PDF 解析：正文按页提取，表格单独抽成 Markdown 并打 `type=table` 标签 |
| `rag/vector_store.py` | 入库：按 md5 去重，正文递归切分，表格整块保留 |
| `rag/rag_service.py` | 检索：向量召回 + 上下文拼接 |
| `agent/tools/agent_tools.py` | 三个工具的定义与路由 |
| `agent/tools/middleware.py` | 工具监控、调用日志、提示词动态切换 |
| `agent/react_agent.py` | Agent 组装、流式输出、工具调用次数上限 |
| `model/factory.py` | 模型工厂：对话模型与 embedding 模型统一创建 |

**一次请求的完整链路**

1. 用户在 Streamlit 输入问题，进入 `ReactAgent.execute_stream`
2. `create_agent` 判断意图，决定调用哪个工具
3. `search_spec` 走表格检索（带 `filter={"type":"table"}`），`search_manual` 走全文检索
4. 检索结果作为 ToolMessage 回到模型，qwen4-max 生成带页码的回答
5. 若判断为对比需求，先调 `enter_compare_mode`，middleware 把 `context["report"]` 置为 `True`，下一轮模型调用自动切换到对比提示词，输出结构化对比表

## 快速开始

### 环境要求

- Python 3.11
- 可访问外网（调用阿里云百炼与硅基流动接口）

### 1. 配置环境变量

Linux / macOS：

```bash
export DASHSCOPE_API_KEY=sk-xxx
export SILICONFLOW_API_KEY=xxx
```

Windows PowerShell：

```powershell
$env:DASHSCOPE_API_KEY="sk-xxx"
$env:SILICONFLOW_API_KEY="xxx"
```

- `DASHSCOPE_API_KEY`：阿里云百炼，用于对话模型 `qwen4-max`
- `SILICONFLOW_API_KEY`：硅基流动，用于 embedding 模型 `BAAI/bge-m3`

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 放入手册

把芯片手册 PDF 放到 `data/manuals/` 目录下，支持任意数量。

本项目实测的 4 份：

| 手册 | 页数 |
|---|---|
| STM32F103x8B 数据手册 | 62 |
| GD32F450xx 数据手册 Rev2.2 | 112 |
| GD32F4xx 用户手册 Rev2.6 | 1019 |
| STC90C51 52RC/RD+ 中文指南 | 341 |

### 4. 建立向量库

```bash
python rag/vector_store.py
```

首次运行会逐份解析并写入向量库，耗时取决于手册页数与网络。已入库的文件按 md5 跳过，重复执行只处理新增文件。

### 5. 启动

```bash
streamlit run app.py
```

浏览器打开 `http://localhost:8501`。

## 项目结构

```
Agent智能体项目2/
├── app.py                      # Streamlit 入口：界面、会话状态、流式渲染
├── agent/
│   ├── react_agent.py          # Agent 组装、执行、流式输出
│   └── tools/
│       ├── agent_tools.py      # search_spec / search_manual / enter_compare_mode
│       └── middleware.py       # 工具监控、模型调用日志、提示词动态切换
├── rag/
│   ├── vector_store.py         # 入库：解析、切分、embedding、md5 去重
│   └── rag_service.py          # 检索服务：全文检索与表格检索
├── model/
│   └── factory.py              # 模型工厂：对话模型与 embedding 模型
├── utils/
│   ├── manual_loader.py        # PDF 解析：正文 + 表格
│   ├── config_handler.py       # YAML 配置加载
│   ├── path_tool.py            # 相对路径转绝对路径
│   └── logger_handler.py       # 日志
├── config/
│   ├── rag.yml                 # 对话模型与 embedding 模型名
│   ├── chroma.yml              # 向量库参数：路径、collection、k、chunk 配置
│   └── prompts.yml             # 提示词文件路径
├── Prompts/
│   ├── main_prompt.txt         # 主提示词：工具说明、回答原则、格式约束
│   └── compare_prompt.txt      # 对比模式提示词
├── data/manuals/               # 芯片手册 PDF（体积大，不入 Git）
├── requirements.txt
└── README.md
```

## 设计要点

**为什么表格单独处理。** 芯片手册的核心信息大量存在于表格中：电气特性、引脚定义、封装参数、外设数量。普通文本切分会把一行表格切成碎片，`|` 和数字一旦错位就失去意义。所以用 pdfplumber 的 `extract_tables()` 把表格抽出来，转成 Markdown 存为独立文档，`metadata.type = "table"`，检索时按类型过滤。

**为什么正文切 500 字、表格不切。** 正文按 500 字切分保证召回粒度；表格一旦切开，表头和数据行分离，模型读到的是无意义的一堆数字。实测表格块最长 2513 字符，在 embedding 模型上下文限制内。

**为什么用 md5 去重。** 入库是幂等的。新增或修改手册后重跑脚本，只处理新文件，已入库的跳过。没有这层保护，重复入库会产生重复向量，检索时同一段内容返回多条，答案里出现重复引用。

**为什么 Chroma 持久化路径放在盘符根目录。** Windows 下 ChromaDB 在路径含非 ASCII 字符（如中文用户名 `C:\Users\XXX`）且向量超过约 1000 条时，索引会写到错误位置，之后每次查询都报 `Error loading hnsw index`。本项目把 `persist_directory` 固定到 `D:/chroma_store` 这类纯英文短路径规避该问题。

**为什么加工具调用次数上限。** ReAct 循环可能陷入“检索—不满意—再检索”的反复。`execute_stream` 里设了 `MAX_TOOL = 5`，达到上限强制终止并让模型基于已有信息作答，避免无限循环。

**为什么用 `stream_mode="values"` 加消息去重。** 该模式在每个节点执行后 emit 完整状态，最终答复可能被 emit 两次。代码里用 `seen_ids` 记录已处理的消息 id，同一条只输出一次，同时避免工具调用被重复计数。

## 已知限制

- 跨文档型号区分：已用 `doc_name` metadata 过滤，把检索范围锁到指定手册，跨厂商串味基本消除。残留问题是 `GD32F4xx 用户手册` 属于系列级文档，问 F450 的具体电气参数仍可能命中同系列其他型号的数值（例如把 F4 系列上限 240 MHz 当成 F450 的 200 MHz），后续需把「系列手册」与「型号数据手册」分层
- 单次检索 `top-k` 固定为 5，未引入 rerank 与混合检索
- 手册封面页信息（如 CPU 主频）有时检索不到，需要模型自行换关键词重查
- 无用户鉴权与多租户隔离，仅适合本地或内网单人使用

## 技术栈

Python 3.11 · LangChain 1.4 · LangGraph 1.2 · ChromaDB 1.5 · Streamlit 1.65 · pdfplumber · 通义千问 qwen4-max · 硅基流动 BAAI/bge-m3
