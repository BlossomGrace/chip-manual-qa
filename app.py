import uuid
import time

import streamlit as st
from agent.react_agent import ReactAgent

# ---------- 页面基础配置（必须放在最前） ----------
st.set_page_config(
    page_title="芯片手册智能问答助手",
    page_icon="🔧",
    layout="centered",
)

# ---------- 暖色简约主题样式 ----------
st.markdown(
    """
    <style>
        .stApp { background-color: #FBF7F2; }
        h1, h2, h3 { color: #3A2E26; }
        .stChatMessage {
            background-color: #FFFFFF;
            border-radius: 16px;
            padding: 12px 16px;
            box-shadow: 0 1px 4px rgba(232, 131, 58, 0.10);
            margin-bottom: 10px;
        }
        .stButton > button {
            background-color: #FBE3D0;
            color: #B5571F;
            border: none;
            border-radius: 12px;
        }
        .stButton > button:hover {
            background-color: #E8833A;
            color: #FFFFFF;
        }
        .welcome-card {
            background: linear-gradient(135deg, #FBE3D0 0%, #FFF6EE 100%);
            border-radius: 20px;
            padding: 24px;
            margin-bottom: 18px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- 会话状态 ----------
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

if "message" not in st.session_state:
    st.session_state["message"] = []

if "starter" not in st.session_state:
    st.session_state["starter"] = None

#thread_id初始化，每次对话生成一个唯一的thread_id
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = str(uuid.uuid4())

AVATAR = {"user": "👤", "assistant": "🤖"}


# ---------- 侧边栏 ----------
with st.sidebar:
    st.markdown("### 🔧 芯片手册智能问答")
    st.caption("STM32 / GD32 / STC 系列手册检索与选型对比")
    st.markdown(
        """
        **可处理的问题：**
        - 电气参数查询（电压、主频、温度、容量）
        - 引脚定义与外设配置说明
        - 多型号参数对比与选型建议
        """
    )
    st.divider()
    if st.button("🗑 清空会话", use_container_width=True):
        st.session_state["message"] = []
        st.session_state["starter"] = None
        st.session_state["thread_id"] = str(uuid.uuid4())   
        st.rerun()

# ---------- 历史消息 ----------
for message in st.session_state["message"]:
    with st.chat_message(message["role"], avatar=AVATAR[message["role"]]):
        st.markdown(message["content"])

# ---------- 欢迎页 + 示例问题（会话为空时展示） ----------
SUGGESTIONS = [
    "STM32F103 的工作电压范围是多少",
    "GD32F450 支持哪些封装",
    "对比 STM32F103 和 GD32F450 的主频和 Flash",
    "STC90C51 有几个串口",
]

if not st.session_state["message"]:
    st.markdown(
        """
        <div class="welcome-card">
            <h2>👋 您好，我是芯片智能问答助手</h2>
            <p style="color:#6B584C;">可以查询STM32、GD32、STC 系列芯片的电气参数、引脚定义和外设特性，也支持多型号对比选型。
            试试下面的问题，或直接在输入框提问。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    for index, question in enumerate(SUGGESTIONS):
        if cols[index % 2].button(question, use_container_width=True):
            st.session_state["starter"] = question
            st.rerun()

# ---------- 输入框 ----------
prompt = st.chat_input("问问电压、主频、引脚，或对比两个型号…")
if st.session_state["starter"]:
    prompt = st.session_state.pop("starter")

# ---------- 处理新提问 ----------
if prompt:
    st.chat_message("user", avatar=AVATAR["user"]).write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})

    response_messages = []
    with st.spinner("手册检索中..."):
        res_stream = st.session_state["agent"].execute_stream(prompt,st.session_state["thread_id"])

        def capture(generator, cache_list):
            for chunk in generator:
                cache_list.append(chunk)
                for char in chunk:
                    time.sleep(0.01)
                    yield char

        with st.chat_message("assistant", avatar=AVATAR["assistant"]):
            st.write_stream(capture(res_stream, response_messages))

        if response_messages:
            full_text = "".join(response_messages)
            st.session_state["message"].append({"role": "assistant", "content": full_text})
        else:
            st.session_state["message"].append(
                {"role": "assistant", "content": "已完成资料检索，但模型没有生成回答，请检查提示词或检索结果！"}
            )

    st.rerun()
