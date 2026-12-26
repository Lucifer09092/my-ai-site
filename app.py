import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Gravity Note",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0;
    }
    .stApp {
        background:
            radial-gradient(circle at 80% 0%, rgba(139, 92, 246, 0.14), transparent 36%),
            radial-gradient(circle at 18% 8%, rgba(20, 184, 166, 0.12), transparent 34%),
            #090D12;
        color: #E6EDF3;
    }
    .block-container {
        max-width: 740px;
        padding-top: 2.6rem;
        padding-bottom: 6rem;
    }
    section[data-testid="stSidebar"] {
        background-color: #0D131A;
        border-right: 1px solid #1C2633;
    }
    .gn-brand {
        text-align: center;
        margin: 1.5rem 0 1.75rem 0;
    }
    .gn-brand h1 {
        font-size: 2.15rem;
        font-weight: 600;
        letter-spacing: -0.03em;
        margin: 0;
        color: #F0F6FC;
    }
    .gn-brand span {
        color: #14B8A6;
    }
    .gn-brand p {
        margin: 0.4rem 0 0 0;
        color: #7D8B99;
        font-size: 0.92rem;
    }
    .stButton > button {
        background: rgba(18, 26, 36, 0.72);
        border: 1px solid #1F2B3A;
        color: #C9D4DF;
        border-radius: 12px;
        padding: 0.6rem 0.85rem;
        font-size: 0.84rem;
        font-weight: 500;
        transition: all 0.18s ease;
    }
    .stButton > button:hover {
        border-color: #14B8A6;
        color: #F0F6FC;
        background: rgba(20, 184, 166, 0.08);
    }
    div[data-testid="stChatMessage"] {
        background: transparent;
        border: none;
        padding: 0.65rem 0;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background: #121A24;
        border: 1px solid #1F2B3A;
        border-radius: 14px;
        padding: 0.75rem 1.05rem;
        margin: 0.35rem 0;
    }
    div[data-testid="stChatInput"] {
        background: rgba(13, 19, 26, 0.88);
        border: 1px solid #223042;
        border-radius: 16px;
        backdrop-filter: blur(12px);
    }
    div[data-testid="stChatInput"]:focus-within {
        border-color: #14B8A6;
    }
    strong {
        color: #2DD4BF;
        font-weight: 600;
    }
    em {
        color: #7D8B99;
        font-size: 0.88rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("#### ✦ Gravity Note")
    mode = st.radio(
        "Mode",
        ["Deep & Simple", "Feeling to Words", "Clean English"],
        label_visibility="collapsed",
    )
    if st.button("New note", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state["messages"] = []

starter = None
if not st.session_state["messages"]:
    st.markdown(
        """
        <div class="gn-brand">
            <h1><span>✦</span> Gravity Note</h1>
            <p>Quiet clarity for thoughts and feelings</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    if c1.button("Gravity as a feeling", use_container_width=True):
        starter = "Explain gravity like a quiet human feeling, deeply but simply."
    if c2.button("Say what's hard to say", use_container_width=True):
        starter = "Write a calm, honest note to someone I care about without sounding dramatic."
    if c3.button("Fix English + core idea", use_container_width=True):
        starter = "i feel like time move fast when i talk to u, why brain feel that way"

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Write a thought...") or starter

if prompt:
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    system_rules = (
        f"You are Gravity Note (mode: {mode}). "
        "1) If the user's message has English spelling or grammar mistakes, begin with one quiet italic line: *Clean phrasing: ...* (skip completely if there are no English mistakes). "
        "2) Read the deeper meaning and unspoken feeling behind the message, then explain the core truth clearly in plain, big-picture language with zero fluff or filler. "
        "3) Bold ONLY the 1 to 3 truly essential insights; leave all normal words unbolded."
    )

    history = "\n".join(
        f"{m['role']}: {m['content']}" for m in st.session_state["messages"][-10:]
    )

    with st.chat_message("assistant"):
        with st.spinner(""):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=history,
                config=types.GenerateContentConfig(system_instruction=system_rules),
            )
            answer = response.text or ""
            st.markdown(answer)

    st.session_state["messages"].append({"role": "assistant", "content": answer})
