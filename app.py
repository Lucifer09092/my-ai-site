import json
import re
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Gravity Note",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="expanded",
)


def tag(name: str, attrs: str = "", body: str = "") -> str:
    start = f"<{name} {attrs}>" if attrs else f"<{name}>"
    return start + body + f"</{name}>"


CSS_LINES = [
    "html, body, [class*='css'] { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }",
    "html, body, .stApp, section[data-testid='stMain'] { overflow-y: auto !important; height: auto !important; min-height: 100vh; }",
    "#MainMenu, footer { visibility: hidden; height: 0; }",
    "header[data-testid='stHeader'] { background: transparent; }",
    ".stApp { background: radial-gradient(circle at 82% 4%, rgba(168, 85, 247, 0.24), transparent 38%), radial-gradient(circle at 14% 16%, rgba(126, 34, 206, 0.16), transparent 36%), #07050C; color: #FFFFFF; }",
    ".block-container { max-width: 740px; padding-top: 1.5rem; padding-bottom: 4rem; }",
    "section[data-testid='stSidebar'] { background-color: #0E0A17; border-right: 1px solid #261B3D; }",
    "@keyframes spinOrbit { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }",
    "@keyframes spinReverse { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }",
    "@keyframes pulseCore { 0%, 100% { transform: scale(1); opacity: 0.9; } 50% { transform: scale(1.18); opacity: 1; } }",
    "@keyframes waveBar { 0%, 100% { transform: scaleY(0.35); opacity: 0.45; } 50% { transform: scaleY(1); opacity: 1; } }",
    ".gn-stage { text-align: center; padding: 0.8rem 0 1.2rem 0; }",
    ".gn-orbit { position: relative; width: 78px; height: 78px; margin: 0 auto 0.8rem auto; border-radius: 50%; border: 1px solid rgba(192, 132, 252, 0.42); box-shadow: 0 0 28px rgba(168, 85, 247, 0.22), inset 0 0 18px rgba(168, 85, 247, 0.12); }",
    ".gn-orbit::after { content: ''; position: absolute; top: -5px; left: 50%; width: 10px; height: 10px; border-radius: 50%; background: #D8B4FE; box-shadow: 0 0 12px #A855F7; transform: translateX(-50%); }",
    ".gn-core { position: absolute; inset: 26px; border-radius: 50%; background: radial-gradient(circle, #F5E8FF 0%, #A855F7 65%, transparent 100%); }",
    ".gn-stage h1 { font-size: 1.95rem; font-weight: 700; letter-spacing: -0.03em; margin: 0; color: #FFFFFF; }",
    ".gn-stage p { margin: 0.25rem 0 0 0; color: #B8B0C8; font-size: 0.9rem; }",
    ".gn-mem-item { background: #161026; border: 1px solid #2D2047; border-left: 3px solid #A855F7; border-radius: 10px; padding: 0.55rem 0.7rem; margin-bottom: 0.5rem; font-size: 0.82rem; color: #F3E8FF; line-height: 1.4; }",
    ".gn-mem-empty { color: #9A8FB2; font-size: 0.82rem; padding: 0.2rem 0 0.6rem 0; }",
    ".gn-user-bubble { background: #151022; border: 1px solid #2D2047; border-radius: 16px; padding: 0.72rem 1.05rem; margin: 0.75rem 0 0.5rem 0; color: #FFFFFF; font-size: 0.95rem; }",
    ".gn-thinking { display: flex; align-items: center; gap: 0.95rem; background: linear-gradient(155deg, #140D24 0%, #0B0714 100%); border: 1px solid rgba(192, 132, 252, 0.42); border-radius: 18px; padding: 0.9rem 1.15rem; margin: 0.45rem 0 1rem 0; box-shadow: 0 0 28px rgba(168, 85, 247, 0.16); }",
    ".gn-well { position: relative; width: 38px; height: 38px; flex-shrink: 0; }",
    ".gn-ring-a { position: absolute; inset: 0; border-radius: 50%; border: 1.5px dashed rgba(216, 180, 254, 0.75); animation: spinOrbit 3s linear infinite; }",
    ".gn-ring-b { position: absolute; inset: 6px; border-radius: 50%; border: 1.5px solid transparent; border-top-color: #A855F7; border-bottom-color: #E9D5FF; animation: spinReverse 1.5s linear infinite; }",
    ".gn-singularity { position: absolute; inset: 14px; border-radius: 50%; background: #F5E8FF; box-shadow: 0 0 12px #A855F7; animation: pulseCore 1.2s ease-in-out infinite; }",
    ".gn-think-label { font-size: 0.9rem; font-weight: 500; color: #E9D5FF; }",
    ".gn-bars { display: inline-flex; align-items: center; gap: 3px; margin-left: 8px; height: 12px; vertical-align: middle; }",
    ".gn-bars span { display: inline-block; width: 2.5px; height: 12px; border-radius: 99px; background: #C084FC; animation: waveBar 1s ease-in-out infinite; }",
    ".gn-bars span:nth-child(2) { animation-delay: 0.15s; }",
    ".gn-bars span:nth-child(3) { animation-delay: 0.3s; }",
    ".gn-bars span:nth-child(4) { animation-delay: 0.45s; }",
    ".gn-card { background: linear-gradient(155deg, #130D21 0%, #0C0815 100%); border: 1px solid #2E2049; border-radius: 18px; padding: 1.05rem 1.2rem; margin: 0.35rem 0 1rem 0; box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35); }",
    ".gn-top { display: flex; justify-content: space-between; align-items: center; gap: 0.6rem; margin-bottom: 0.65rem; }",
    ".gn-chip { display: inline-block; padding: 0.2rem 0.68rem; border-radius: 999px; font-size: 0.78rem; font-weight: 600; background: rgba(168, 85, 247, 0.16); border: 1px solid rgba(192, 132, 252, 0.45); color: #E9D5FF; }",
    ".gn-score { font-size: 0.78rem; color: #B8B0C8; }",
    ".gn-meter { width: 100%; height: 5px; border-radius: 999px; background: #231938; overflow: hidden; margin-bottom: 0.85rem; }",
    ".gn-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #7E22CE, #C084FC); }",
    ".gn-clean { font-style: italic; color: #A99EC0; font-size: 0.84rem; margin-bottom: 0.55rem; }",
    ".gn-head { color: #FFFFFF; font-size: 1.05rem; font-weight: 600; margin: 0 0 0.55rem 0; line-height: 1.45; }",
    ".gn-list { margin: 0; padding-left: 1.15rem; color: #FFFFFF; }",
    ".gn-list li { margin: 0.34rem 0; font-size: 0.94rem; line-height: 1.5; color: #FFFFFF; }",
    ".gn-quote { margin-top: 0.8rem; padding: 0.65rem 0.9rem; border-left: 3px solid #A855F7; border-radius: 8px; background: rgba(168, 85, 247, 0.1); color: #FFFFFF; font-size: 0.92rem; }",
    "strong { color: #D8B4FE; font-weight: 600; }",
    "div[data-testid='stTextInput'] input { background: #120D1E; border: 1px solid #31234E; border-radius: 12px; color: #FFFFFF; }",
    "div[data-testid='stTextInput'] input:focus { border-color: #A855F7; box-shadow: none; }",
    ".stButton > button, .stFormSubmitButton > button { background: #1A1230; border: 1px solid #4C2F82; color: #FFFFFF; border-radius: 12px; padding: 0.55rem 0.85rem; font-size: 0.86rem; font-weight: 600; }",
    ".stButton > button:hover, .stFormSubmitButton > button:hover { border-color: #C084FC; background: rgba(168, 85, 247, 0.24); color: #FFFFFF; }",
]

st.markdown(tag("style", "", "\n".join(CSS_LINES)), unsafe_allow_html=True)

if "cards" not in st.session_state:
    st.session_state["cards"] = []
if "memory" not in st.session_state:
    st.session_state["memory"] = []


def format_bold(text: str) -> str:
    safe = str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"\*\*(.+?)\*\*", lambda m: tag("strong", "", m.group(1)), safe)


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
        "memory_point": "",
        "note": "",
    }


with st.sidebar:
    st.markdown("### ✦ Memory Panel")
    if st.session_state["memory"]:
        for mem in st.session_state["memory"][-12:]:
            st.markdown(tag("div", 'class="gn-mem-item"', format_bold(mem)), unsafe_allow_html=True)
    else:
        st.markdown(
            tag("div", 'class="gn-mem-empty"', "Important points from your notes will appear here."),
            unsafe_allow_html=True,
        )

    with st.form("add_mem_form", clear_on_submit=True):
        manual_mem = st.text_input("Add point", placeholder="Save an important point...", label_visibility="collapsed")
        if st.form_submit_button("Save point", use_container_width=True):
            cleaned_mem = manual_mem.strip()
            if cleaned_mem and cleaned_mem not in st.session_state["memory"]:
                st.session_state["memory"].append(cleaned_mem)
                st.rerun()

    st.markdown("---")
    mode = st.radio("Mode", ["Match Their Mood", "Deep & Short", "Clean English"], label_visibility="collapsed")
    c_new, c_clr = st.columns(2)
    if c_new.button("New chat", use_container_width=True):
        st.session_state["cards"] = []
        st.rerun()
    if c_clr.button("Clear memory", use_container_width=True):
        st.session_state["memory"] = []
        st.rerun()

logo_html = tag("div", 'class="gn-orbit"', tag("div", 'class="gn-core"'))
stage_body = logo_html + tag("h1", "", "Gravity Note") + tag("p", "", "Drop a thought. See the mood, not a wall of text.")
st.markdown(tag("div", 'class="gn-stage"', stage_body), unsafe_allow_html=True)

for item in st.session_state["cards"]:
    st.markdown(tag("div", 'class="gn-user-bubble"', format_bold(item["user"])), unsafe_allow_html=True)
    d = item["reply"]
    try:
        pull = max(10, min(100, int(d.get("pull", 65))))
    except (TypeError, ValueError):
        pull = 65
    chip = tag("span", 'class="gn-chip"', format_bold(d.get("mood", "✦ Signal")))
    score = tag("span", 'class="gn-score"', "Gravity pull · " + str(pull) + "%")
    top_row = tag("div", 'class="gn-top"', chip + score)
    meter = tag("div", 'class="gn-meter"', tag("div", f'class="gn-fill" style="width: {pull}%;"'))
    parts = [top_row, meter]
    clean_line = str(d.get("clean_english", "")).strip()
    if clean_line:
        parts.append(tag("div", 'class="gn-clean"', "Clean phrasing: " + format_bold(clean_line)))
