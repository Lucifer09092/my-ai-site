import json
import re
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
    html, body, .stApp, section[data-testid="stMain"] {
        overflow-y: auto !important;
        height: auto !important;
        min-height: 100vh;
    }
    #MainMenu, footer {
        visibility: hidden;
        height: 0;
    }
    header[data-testid="stHeader"] {
        background: transparent;
    }
    .stApp {
        background:
            radial-gradient(circle at 82% 4%, rgba(168, 85, 247, 0.24), transparent 38%),
            radial-gradient(circle at 14% 16%, rgba(126, 34, 206, 0.16), transparent 36%),
            #07050C;
        color: #FFFFFF;
    }
    .block-container {
        max-width: 740px;
        padding-top: 1.8rem;
        padding-bottom: 7.5rem;
    }
    section[data-testid="stSidebar"] {
        background-color: #0E0A17;
        border-right: 1px solid #261B3D;
    }
    @keyframes spinOrbit {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    @keyframes spinReverse {
        from { transform: rotate(360deg); }
        to { transform: rotate(0deg); }
    }
    @keyframes pulseCore {
        0%, 100% { transform: scale(1); opacity: 0.9; }
        50% { transform: scale(1.18); opacity: 1; }
    }
    @keyframes waveBar {
        0%, 100% { transform: scaleY(0.35); opacity: 0.45; }
        50% { transform: scaleY(1); opacity: 1; }
    }
    .gn-stage {
        text-align: center;
        padding: 1.2rem 0 1rem 0;
    }
    .gn-orbit {
        position: relative;
        width: 84px;
        height: 84px;
        margin: 0 auto 0.95rem auto;
        border-radius: 50%;
        border: 1px solid rgba(192, 132, 252, 0.4);
        box-shadow: 0 0 30px rgba(168, 85, 247, 0.22), inset 0 0 20px rgba(168, 85, 247, 0.12);
    }
    .gn-orbit::after {
        content: "";
        position: absolute;
        top: -5px;
        left: 50%;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #D8B4FE;
        box-shadow: 0 0 12px #A855F7;
        transform: translateX(-50%);
    }
    .gn-core {
        position: absolute;
        inset: 29px;
        border-radius: 50%;
        background: radial-gradient(circle, #F5E8FF 0%, #A855F7 65%, transparent 100%);
    }
    .gn-stage h1 {
        font-size: 2.05rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        margin: 0;
        color: #FFFFFF;
    }
    .gn-stage p {
        margin: 0.3rem 0 0 0;
        color: #B8B0C8;
        font-size: 0.9rem;
    }
    .gn-user-bubble {
        background: #151022;
        border: 1px solid #2D2047;
        border-radius: 16px;
        padding: 0.72rem 1.05rem;
        margin: 0.85rem 0 0.55rem 0;
        color: #FFFFFF;
        font-size: 0.96rem;
    }
    .gn-thinking {
        display: flex;
        align-items: center;
        gap: 0.95rem;
        background: linear-gradient(155deg, #140D24 0%, #0B0714 100%);
        border: 1px solid rgba(192, 132, 252, 0.38);
        border-radius: 18px;
        padding: 0.9rem 1.15rem;
        margin: 0.35rem 0 1rem 0;
        box-shadow: 0 0 28px rgba(168, 85, 247, 0.14);
    }
    .gn-well {
        position: relative;
        width: 38px;
        height: 38px;
        flex-shrink: 0;
    }
    .gn-ring-a {
        position: absolute;
        inset: 0;
        border-radius: 50%;
        border: 1.5px dashed rgba(216, 180, 254, 0.7);
        animation: spinOrbit 3.4s linear infinite;
    }
    .gn-ring-b {
        position: absolute;
        inset: 6px;
        border-radius: 50%;
        border: 1.5px solid transparent;
        border-top-color: #A855F7;
        border-bottom-color: #E9D5FF;
        animation: spinReverse 1.7s linear infinite;
    }
    .gn-singularity {
        position: absolute;
        inset: 14px;
        border-radius: 50%;
        background: #F5E8FF;
        box-shadow: 0 0 12px #A855F7;
        animation: pulseCore 1.4s ease-in-out infinite;
    }
    .gn-think-label {
        font-size: 0.9rem;
        font-weight: 500;
        color: #E9D5FF;
    }
    .gn-bars {
        display: inline-flex;
        align-items: center;
        gap: 3px;
        margin-left: 8px;
        height: 12px;
        vertical-align: middle;
    }
    .gn-bars span {
        display: inline-block;
        width: 2.5px;
        height: 12px;
        border-radius: 99px;
        background: #C084FC;
        animation: waveBar 1.1s ease-in-out infinite;
    }
    .gn-bars span:nth-child(2) { animation-delay: 0.15s; }
    .gn-bars span:nth-child(3) { animation-delay: 0.3s; }
    .gn-bars span:nth-child(4) { animation-delay: 0.45s; }
    .gn-card {
        background: linear-gradient(155deg, #130D21 0%, #0C0815 100%);
        border: 1px solid #2E2049;
        border-radius: 18px;
        padding: 1.05rem 1.2rem;
        margin: 0.35rem 0 1rem 0;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
    }
    .gn-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 0.65rem;
    }
    .gn-chip {
        display: inline-block;
        padding: 0.2rem 0.68rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(168, 85, 247, 0.16);
        border: 1px solid rgba(192, 132, 252, 0.45);
        color: #E9D5FF;
    }
    .gn-score {
        font-size: 0.78rem;
        color: #B8B0C8;
    }
    .gn-meter {
        width: 100%;
        height: 5px;
        border-radius: 999px;
        background: #231938;
        overflow: hidden;
        margin-bottom: 0.85rem;
    }
    .gn-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #7E22CE, #C084FC);
    }
    .gn-clean {
        font-style: italic;
        color: #A99EC0;
        font-size: 0.84rem;
        margin-bottom: 0.55rem;
    }
    .gn-head {
        color: #FFFFFF;
        font-size: 1.05rem;
        font-weight: 600;
        margin: 0 0 0.55rem 0;
        line-height: 1.45;
    }
    .gn-list {
        margin: 0;
        padding-left: 1.15rem;
        color: #FFFFFF;
    }
    .gn-list li {
        margin: 0.34rem 0;
        font-size: 0.94rem;
        line-height: 1.5;
        color: #FFFFFF;
    }
    .gn-quote {
        margin-top: 0.8rem;
        padding: 0.65rem 0.9rem;
        border-left: 3px solid #A855F7;
        border-radius: 8px;
        background: rgba(168, 85, 247, 0.1);
        color: #FFFFFF;
        font-size: 0.92rem;
    }
    strong {
        color: #D8B4FE;
        font-weight: 600;
    }
    div[data-testid="stTextInput"] input {
        background: #120D1E;
        border: 1px solid #31234E;
        border-radius: 12px;
        color: #FFFFFF;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #A855F7;
        box-shadow: none;
    }
    .stButton > button {
        background: #130E20;
        border: 1px solid #2D2047;
        color: #FFFFFF;
        border-radius: 12px;
        padding: 0.6rem 0.8rem;
        font-size: 0.84rem;
        font-weight: 500;
        transition: all 0.18s ease;
    }
    .stButton > button:hover {
        border-color: #A855F7;
        background: rgba(168, 85, 247, 0.16);
        color: #FFFFFF;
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
        ["Match Their Mood", "Deep & Short", "Clean English"],
        label_visibility="collapsed",
    )
    if st.button("New note", use_container_width=True):
        st.session_state["cards"] = []
        st.rerun()

if "cards" not in st.session_state:
    st.session_state["cards"] = []


def format_bold(text: str) -> str:
    safe = (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)


def parse_reply(raw: str) -> dict:
    cleaned = raw.strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            pass
    return {
        "mood": "✦ Calm Signal",
        "pull": 68,
        "clean_english": "",
        "headline": cleaned[:180],
        "points": [],
        "note": "",
    }


def matches_query(item: dict, query: str) -> bool:
    if not query:
        return True
    q = query.lower()
    d = item["reply"]
    haystack = " ".join(
        [
            str(item.get("user", "")),
            str(d.get("mood", "")),
            str(d.get("headline", "")),
            str(d.get("note", "")),
            " ".join(str(p) for p in (d.get("points") or [])),
        ]
    ).lower()
    return q in haystack


with st.form("search_form", clear_on_submit=False):
    sc1, sc2 = st.columns([4, 1])
    search_text = sc1.text_input(
        "Search",
        placeholder="Search notes or ask something...",
        label_visibility="collapsed",
    )
    ask_clicked = sc2.form_submit_button("Ask", use_container_width=True)

starter = None
if not st.session_state["cards"]:
    st.markdown(
        """
