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
            radial-gradient(circle at 82% 4%, rgba(168, 85, 247, 0.22), transparent 38%),
            radial-gradient(circle at 14% 12%, rgba(126, 34, 206, 0.16), transparent 36%),
            #07050C;
        color: #FFFFFF;
    }
    .block-container {
        max-width: 760px;
        padding-top: 2.4rem;
        padding-bottom: 6rem;
    }
    section[data-testid="stSidebar"] {
        background-color: #0E0A17;
        border-right: 1px solid #261B3D;
    }
    .gn-brand {
        text-align: center;
        margin: 1.4rem 0 1.6rem 0;
    }
    .gn-brand h1 {
        font-size: 2.15rem;
        font-weight: 600;
        letter-spacing: -0.03em;
        margin: 0;
        color: #FFFFFF;
    }
    .gn-brand span {
        color: #C084FC;
    }
    .gn-brand p {
        margin: 0.35rem 0 0 0;
        color: #B8B0C8;
        font-size: 0.92rem;
    }
    .stButton > button {
        background: #130E20;
        border: 1px solid #2D2047;
        color: #FFFFFF;
        border-radius: 12px;
        padding: 0.6rem 0.85rem;
        font-size: 0.84rem;
        font-weight: 500;
        transition: all 0.18s ease;
    }
    .stButton > button:hover {
        border-color: #A855F7;
        background: rgba(168, 85, 247, 0.14);
        color: #FFFFFF;
    }
    div[data-testid="stChatMessage"] {
        background: transparent;
        border: none;
        padding: 0.7rem 0;
        color: #FFFFFF;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background: #151022;
        border: 1px solid #2D2047;
        border-radius: 16px;
        padding: 0.8rem 1.1rem;
        margin: 0.4rem 0;
    }
    div[data-testid="stMarkdownContainer"] p,
    div[data-testid="stMarkdownContainer"] li {
        color: #FFFFFF;
        line-height: 1.65;
        font-size: 0.98rem;
    }
    div[data-testid="stMarkdownContainer"] h2,
    div[data-testid="stMarkdownContainer"] h3 {
        color: #FFFFFF;
        font-size: 1.08rem;
        font-weight: 600;
        margin: 1rem 0 0.45rem 0;
        letter-spacing: -0.01em;
    }
    strong {
        color: #D8B4FE;
        font-weight: 600;
    }
    em {
        color: #A99EC0;
        font-size: 0.88rem;
    }
    div[data-testid="stChatInput"] {
        background: #120D1E;
        border: 1px solid #31234E;
        border-radius: 16px;
    }
    div[data-testid="stChatInput"]:focus-within {
        border-color: #A855F7;
    }
    div[data-testid="stChatInput"] textarea {
        color: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### ✦ Gravity Note")
    mode = st.radio(
        "Mode",
        ["Match Their Mood", "Deep & Simple", "Clean English"],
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
            <p>Reads the feeling behind every line</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    if c1.button("Read what I really mean", use_container_width=True):
        starter = "I keep acting fine around everyone, but honestly I feel completely drained."
    if c2.button("Turn a feeling into words", use_container_width=True):
        starter = "Write a calm, real message to someone I miss without sounding desperate."
    if c3.button("Fix English + deep reply", use_container_width=True):
        starter = "i feel like time move fast when i talk to u, why brain feel that way"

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
        f"You are Gravity Note (mode: {mode}). Write with emotional intelligence, clarity, and structure like a sharp, warm AI assistant — never robotic, generic, or preachy. "
        "1) Match the user's language (English, Roman Urdu, or Urdu) and emotional energy right away — calm when they are hurting, warm when they are hopeful, grounded when they are confused, light when they joke. "
        "2) If the user wrote English with spelling or grammar mistakes, begin with one quiet italic line: *Clean phrasing: ...* (skip completely if there are no English mistakes or if they wrote in Roman Urdu/Urdu). "
        "3) Open with one direct, resonant sentence that names what they are actually feeling or asking. "
        "4) When the thought has more than one part, add short clean `###` headings and crisp single-idea bullet points; for a short emotional moment, stay natural and concise without forced headings. "
        "5) Bold only the 1 to 3 words or core takeaways that truly deserve emphasis; keep everything else plain white text."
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
