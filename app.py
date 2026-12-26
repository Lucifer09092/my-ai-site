import json
import re
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Gravity Note",
    page_icon="G",
    layout="wide",
    initial_sidebar_state="expanded",
)

STYLES = """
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
    background: #0B0D12;
    color: #F3F4F6;
}
.block-container {
    max-width: 780px;
    padding-top: 2rem;
    padding-bottom: 3.5rem;
}
section[data-testid="stSidebar"] {
    background: #10131B;
    border-right: 1px solid #1F2433;
}
.gn-header {
    display: flex;
    align-items: center;
    gap: 14px;
    padding-bottom: 1.25rem;
    margin-bottom: 1.25rem;
    border-bottom: 1px solid #1F2433;
}
.gn-mark {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.28);
}
.gn-mark span {
    color: #FFFFFF;
    font-size: 1.35rem;
    font-weight: 700;
    letter-spacing: -0.04em;
    line-height: 1;
}
.gn-brand-title {
    margin: 0;
    font-size: 1.35rem;
    font-weight: 700;
    color: #F9FAFB;
    letter-spacing: -0.02em;
    line-height: 1.2;
}
.gn-brand-sub {
    margin: 0.2rem 0 0 0;
    font-size: 0.86rem;
    color: #9CA3AF;
}
.gn-mem-card {
    background: #161A25;
    border: 1px solid #252B3D;
    border-left: 3px solid #6366F1;
    border-radius: 8px;
    padding: 0.55rem 0.7rem;
    margin-bottom: 0.5rem;
    color: #E5E7EB;
    font-size: 0.82rem;
    line-height: 1.4;
}
.gn-mem-empty {
    color: #9CA3AF;
    font-size: 0.82rem;
    padding: 0.25rem 0 0.6rem 0;
    line-height: 1.45;
}
.gn-user-msg {
    background: #171B26;
    border: 1px solid #262C3F;
    border-radius: 12px;
    padding: 0.78rem 1rem;
    margin: 0.9rem 0 0.5rem 0;
    color: #F9FAFB;
    font-size: 0.95rem;
    line-height: 1.5;
}
.gn-reply-card {
    background: #12151E;
    border: 1px solid #23293A;
    border-radius: 12px;
    padding: 1.05rem 1.2rem;
    margin: 0.25rem 0 1.15rem 0;
}
.gn-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.6rem;
}
.gn-badge {
    display: inline-block;
    background: rgba(99, 102, 241, 0.14);
    border: 1px solid rgba(129, 140, 248, 0.35);
    color: #C7D2FE;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 0.18rem 0.6rem;
    border-radius: 6px;
}
.gn-weight {
    font-size: 0.76rem;
    color: #9CA3AF;
}
.gn-bar-bg {
    width: 100%;
    height: 4px;
    background: #1F2433;
    border-radius: 99px;
    overflow: hidden;
    margin-bottom: 0.85rem;
}
.gn-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #6366F1, #A78BFA);
}
.gn-clean {
    font-size: 0.84rem;
    color: #A5B4FC;
    background: rgba(99, 102, 241, 0.08);
    border-radius: 6px;
    padding: 0.45rem 0.7rem;
    margin-bottom: 0.65rem;
}
.gn-headline {
    color: #F9FAFB;
    font-size: 1.02rem;
    font-weight: 600;
    line-height: 1.48;
    margin-bottom: 0.55rem;
}
.gn-bullets {
    margin: 0;
    padding-left: 1.15rem;
    color: #D1D5DB;
}
.gn-bullets li {
    margin: 0.32rem 0;
    font-size: 0.93rem;
    line-height: 1.5;
}
.gn-takeaway {
    margin-top: 0.8rem;
    padding: 0.6rem 0.85rem;
    border-left: 3px solid #6366F1;
    background: #171B26;
    border-radius: 6px;
    color: #E5E7EB;
    font-size: 0.9rem;
}
strong {
    color: #C7D2FE;
    font-weight: 600;
}
@keyframes gnSpin {
    to { transform: rotate(360deg); }
}
@keyframes gnPulse {
    0%, 100% { opacity: 0.35; }
    50% { opacity: 1; }
}
.gn-thinking-box {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #141824;
    border: 1px solid #313A54;
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    margin: 0.4rem 0 1rem 0;
}
.gn-spinner {
    width: 18px;
    height: 18px;
    border: 2px solid rgba(129, 140, 248, 0.25);
    border-top-color: #818CF8;
    border-radius: 50%;
    animation: gnSpin 0.75s linear infinite;
    flex-shrink: 0;
}
.gn-think-text {
    font-size: 0.9rem;
    font-weight: 500;
    color: #E5E7EB;
    animation: gnPulse 1.3s ease-in-out infinite;
}
.gn-composer-label {
    font-size: 0.78rem;
    font-weight: 600;
    color: #9CA3AF;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin: 1rem 0 0.4rem 0;
}
div[data-testid="stTextInput"] input {
    background: #131722;
    border: 1px solid #2A3146;
    border-radius: 10px;
    color: #F9FAFB;
    padding: 0.62rem 0.85rem;
    font-size: 0.94rem;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #6366F1;
    box-shadow: 0 0 0 1px #6366F1;
}
.stButton > button, .stFormSubmitButton > button {
    background: #6366F1;
    border: 1px solid #6366F1;
    color: #FFFFFF;
    border-radius: 10px;
    padding: 0.56rem 0.9rem;
    font-size: 0.88rem;
    font-weight: 600;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    background: #4F46E5;
    border-color: #4F46E5;
    color: #FFFFFF;
}
</style>
"""

st.markdown(STYLES, unsafe_allow_html=True)

if "notes" not in st.session_state:
    st.session_state["notes"] = []
if "memory" not in st.session_state:
    st.session_state["memory"] = []


def escape_and_bold(text: str) -> str:
    safe = (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)


def parse_json_reply(raw: str) -> dict:
    cleaned = raw.strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            obj = json.loads(match.group(0))
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    return {
        "mood": "Note",
        "pull": 65,
        "clean_english": "",
        "headline": cleaned[:200],
        "points": [],
        "memory_point": "",
        "note": "",
    }


def render_card(entry: dict) -> None:
    st.markdown(
        f'<div class="gn-user-msg">{escape_and_bold(entry["user"])}</div>',
        unsafe_allow_html=True,
    )
    data = entry["reply"]
    try:
        weight = max(10, min(100, int(data.get("pull", 65))))
    except (TypeError, ValueError):
        weight = 65

    mood_label = escape_and_bold(data.get("mood", "Note"))
    clean_text = str(data.get("clean_english", "")).strip()
    clean_block = (
        f'<div class="gn-clean">Clean English: {escape_and_bold(clean_text)}</div>'
        if clean_text
        else ""
    )
    headline_html = escape_and_bold(data.get("headline", ""))
    pts = [str(p).strip() for p in (data.get("points") or []) if str(p).strip()][:3]
    bullets_block = (
        '<ul class="gn-bullets">'
        + "".join(f"<li>{escape_and_bold(p)}</li>" for p in pts)
        + "</ul>"
        if pts
        else ""
    )
    note_text = str(data.get("note", "")).strip()
    takeaway_block = (
        f'<div class="gn-takeaway">{escape_and_bold(note_text)}</div>'
        if note_text
        else ""
    )

    card_html = (
        '<div class="gn-reply-card">'
        '<div class="gn-meta">'
        f'<span class="gn-badge">{mood_label}</span>'
        f'<span class="gn-weight">Signal weight: {weight}%</span>'
        "</div>"
        f'<div class="gn-bar-bg"><div class="gn-bar-fill" style="width: {weight}%;"></div></div>'
        f"{clean_block}"
        f'<div class="gn-headline">{headline_html}</div>'
        f"{bullets_block}"
        f"{takeaway_block}"
        "</div>"
    )
    st.markdown(card_html, unsafe_allow_html=True)


with st.sidebar:
    st.markdown("### Memory Panel")
    if st.session_state["memory"]:
        for idx, point in enumerate(st.session_state["memory"][-12:], start=1):
            st.markdown(
                f'<div class="gn-mem-card">{idx}. {escape_and_bold(point)}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div class="gn-mem-empty">Important takeaways from your questions are saved here automatically.</div>',
            unsafe_allow_html=True,
        )

    with st.form("manual_memory_form", clear_on_submit=True):
        mem_input = st.text_input(
            "Add memory point",
            placeholder="Add an important point...",
            label_visibility="collapsed",
        )
        if st.form_submit_button("Save point", use_container_width=True):
            val = mem_input.strip()
            if val and val not in st.session_state["memory"]:
                st.session_state["memory"].append(val)
                st.rerun()

    st.markdown("---")
    mode = st.radio(
        "Response style",
        ["Match Their Mood", "Deep & Short", "Clean English"],
    )
    col_a, col_b = st.columns(2)
    if col_a.button("New chat", use_container_width=True):
        st.session_state["notes"] = []
        st.rerun()
    if col_b.button("Clear memory", use_container_width=True):
        st.session_state["memory"] = []
        st.rerun()

header_html = (
    '<div class="gn-header">'
    '<div class="gn-mark"><span>G</span></div>'
    "<div>"
    '<h1 class="gn-brand-title">Gravity Note</h1>'
    '<p class="gn-brand-sub">Clear, structured answers with automatic key-point memory.</p>'
    "</div>"
    "</div>"
)
st.markdown(header_html, unsafe_allow_html=True)

for item in st.session_state["notes"]:
    render_card(item)

live_area = st.empty()

