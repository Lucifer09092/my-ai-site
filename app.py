import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Gravity Note", page_icon="✦", layout="wide")

BG = "#0B1117"
SURFACE = "#121A24"
BORDER = "#223042"
ACCENT = "#14B8A6"
GLOW = "#8B5CF6"
TEXT = "#E6EDF3"
MUTED = "#8B98A5"

with st.sidebar:
    st.markdown("### ✦ Gravity Note")
    st.caption("Science in form. Feeling in every line.")
    mode = st.radio(
        "Mode",
        ["Deep & Simple", "Feeling to Words", "Clean English Fix"],
    )
    if st.button("New Note", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()
    st.divider()
    st.caption("Locked theme: Orbit Pulse")

st.markdown(
    f"""
    <style>
    .stApp {{
        background: radial-gradient(circle at 84% 6%, {GLOW}28 0%, transparent 38%),
                    radial-gradient(circle at 12% 16%, {ACCENT}22 0%, transparent 34%),
                    {BG};
        color: {TEXT};
    }}
    section[data-testid="stSidebar"] {{
        background-color: {SURFACE};
        border-right: 1px solid {BORDER};
    }}
    .gn-hero {{
        padding: 1.35rem 1.6rem;
        border-radius: 18px;
        background: linear-gradient(135deg, {SURFACE}E6 0%, {BG}CC 100%);
        border: 1px solid {BORDER};
        margin-bottom: 1.1rem;
    }}
    .gn-badge {{
        display: inline-block;
        padding: 0.22rem 0.7rem;
        border-radius: 999px;
        font-size: 0.76rem;
        letter-spacing: 0.03em;
        color: {ACCENT};
        border: 1px solid {ACCENT}66;
        margin-bottom: 0.5rem;
    }}
    .gn-hero h1 {{
        margin: 0;
        font-size: 2rem;
        color: {TEXT};
        letter-spacing: -0.02em;
    }}
    .gn-hero p {{
        margin: 0.4rem 0 0 0;
        color: {MUTED};
        font-size: 0.96rem;
        max-width: 680px;
    }}
    .stButton > button {{
        border-radius: 999px;
        border: 1px solid {BORDER};
        background-color: {SURFACE};
        color: {TEXT};
        transition: border-color 0.2s ease, color 0.2s ease;
    }}
    .stButton > button:hover {{
        border-color: {ACCENT};
        color: {ACCENT};
    }}
    div[data-testid="stChatMessage"] {{
        background-color: {SURFACE}C4;
        border: 1px solid {BORDER};
        border-radius: 14px;
        padding: 0.9rem 1.15rem;
    }}
    strong {{
        color: {ACCENT};
        font-weight: 600;
    }}
    em {{
        color: {MUTED};
    }}
    </style>
    <div class="gn-hero">
        <span class="gn-badge">✦ ORBIT PULSE · LOCKED</span>
        <h1>Gravity Note</h1>
        <p>Write freely in English, rough English, or Roman Urdu. Mistakes are quietly cleaned, ideas stay deep yet simple, and only essential points stand out.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state["messages"] = []

c1, c2, c3 = st.columns(3)
starter = None
if c1.button("Explain gravity like a feeling", use_container_width=True):
    starter = "Explain gravity like a quiet human feeling, deeply but simply."
if c2.button("Turn silence into a short note", use_container_width=True):
    starter = "Help me write a calm, honest note to someone I care about without sounding dramatic."
if c3.button("Fix my English & explain simply", use_container_width=True):
    starter = "i feel like time move fast when i talk to u, explain why brain feel that way"

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Write a thought, feeling, or question...") or starter

if prompt:
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    system_rules = (
        f"You are Gravity Note (mode: {mode}). "
        "1) If the user's message has English spelling or grammar mistakes, silently understand it and start with one quiet italic line: *Clean phrasing: ...* (omit this line if there are no English mistakes). "
        "2) Understand the message deeply, including unspoken emotion or intent, and explain the core meaning in plain, clear, big-picture language without filler. "
        "3) Bold ONLY the 1 to 3 truly essential points; keep all ordinary text unbolded so highlighting stays meaningful."
    )

    history_text = "\n".join(
        f"{m['role']}: {m['content']}" for m in st.session_state["messages"][-8:]
    )

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=history_text,
                config=types.GenerateContentConfig(system_instruction=system_rules),
            )
            answer = response.text or ""
            st.markdown(answer)

    st.session_state["messages"].append({"role": "assistant", "content": answer})
