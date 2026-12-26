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

if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "memory" not in st.session_state:
    st.session_state["memory"] = []


def safe_html(text: str) -> str:
    esc = (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)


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
        "lead": cleaned[:220],
        "followup": "",
        "points": [],
        "clean_english": "",
        "memory_point": "",
    }


def render_turn(turn: dict) -> None:
    st.markdown(
        '<div class="gn-user-row"><div class="gn-user-pill">'
        + safe_html(turn["user"])
        + "</div></div>",
        unsafe_allow_html=True,
    )
    rep = turn["reply"]
    parts = ['<div class="gn-ai-block">']
    clean_line = str(rep.get("clean_english", "")).strip()
    if clean_line:
        parts.append(
            '<div class="gn-clean-note">Clean phrasing: '
            + safe_html(clean_line)
            + "</div>"
        )
    lead = str(rep.get("lead", "")).strip()
    if lead:
        parts.append("<p>" + safe_html(lead) + "</p>")
    pts = [str(p).strip() for p in (rep.get("points") or []) if str(p).strip()][:3]
    if pts:
        parts.append("<ul>" + "".join("<li>" + safe_html(p) + "</li>" for p in pts) + "</ul>")
    followup = str(rep.get("followup", "")).strip()
    if followup:
        parts.append("<p>" + safe_html(followup) + "</p>")
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


with st.sidebar:
    st.markdown("### Light Control")
    light_level = st.slider(
        "Ambient purple light",
        min_value=0,
        max_value=100,
        value=35,
        step=5,
        label_visibility="collapsed",
    )
    st.caption(f"Glow intensity: {light_level}%")
    st.markdown("---")
    st.markdown("### Memory")
    if st.session_state["memory"]:
        for idx, item in enumerate(st.session_state["memory"][-12:], start=1):
            st.markdown(
                '<div class="gn-mem-card">' + str(idx) + ". " + safe_html(item) + "</div>",
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div class="gn-mem-empty">Important points save here automatically.</div>',
            unsafe_allow_html=True,
        )
    with st.form("mem_form", clear_on_submit=True):
        new_note = st.text_input(
            "Memory note",
            placeholder="Add key point...",
            label_visibility="collapsed",
        )
        if st.form_submit_button("Save", use_container_width=True):
            val = new_note.strip()
            if val and val not in st.session_state["memory"]:
                st.session_state["memory"].append(val)
                st.rerun()
    st.markdown("---")
    c1, c2 = st.columns(2)
    if c1.button("New chat", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()
    if c2.button("Clear memory", use_container_width=True):
        st.session_state["memory"] = []
        st.rerun()

top_glow = round((light_level / 100.0) * 0.28, 3)
side_glow = round((light_level / 100.0) * 0.18, 3)
surface_tint = round(0.04 + (light_level / 100.0) * 0.08, 3)

CSS = f"""
<style>
html, body, [class*="css"] {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}}
html, body, .stApp, section[data-testid="stMain"] {{
    overflow-y: auto !important;
    background:
        radial-gradient(circle at 86% 6%, rgba(168, 85, 247, {top_glow}), transparent 42%),
        radial-gradient(circle at 12% 14%, rgba(126, 34, 206, {side_glow}), transparent 38%),
        #09070D;
    color: #EFEAF6;
}}
#MainMenu, footer {{
    visibility: hidden;
    height: 0;
}}
header[data-testid="stHeader"] {{
    background: transparent;
}}
section[data-testid="stSidebar"] {{
    background-color: #060509;
    border-right: 1px solid rgba(192, 132, 252, 0.14);
}}
.block-container {{
    max-width: 760px;
    padding-top: 1.5rem;
    padding-bottom: 6.5rem;
}}
.gn-topbar {{
    display: flex;
    align-items: center;
    gap: 11px;
    padding-bottom: 0.95rem;
    margin-bottom: 1.4rem;
    border-bottom: 1px solid rgba(192, 132, 252, 0.14);
}}
.gn-logo {{
    width: 32px;
    height: 32px;
    border-radius: 12px;
    background: linear-gradient(135deg, #9333EA 0%, #C084FC 100%);
    color: #09070D;
    font-weight: 800;
    font-size: 0.96rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}
.gn-title {{
    font-size: 0.98rem;
    font-weight: 600;
    color: #F6F2FC;
}}
.gn-user-row {{
    display: flex;
    justify-content: flex-end;
    margin: 1.1rem 0 0.75rem 0;
}}
.gn-user-pill {{
    background: rgba(168, 85, 247, {surface_tint + 0.09:.3f});
    border: 1px solid rgba(192, 132, 252, 0.24);
    color: #F6F2FC;
    padding: 0.62rem 1.15rem;
    border-radius: 24px;
    max-width: 78%;
    font-size: 0.95rem;
    line-height: 1.45;
}}
.gn-ai-block {{
    margin: 0.25rem 0 1.45rem 0;
    color: #EAE4F2;
    font-size: 0.96rem;
    line-height: 1.65;
}}
.gn-ai-block p {{
    margin: 0 0 0.7rem 0;
}}
.gn-ai-block ul {{
    margin: 0.35rem 0 0.75rem 1.25rem;
    padding: 0;
}}
.gn-ai-block li {{
    margin: 0.3rem 0;
}}
.gn-ai-block li::marker {{
    color: #C084FC;
}}
.gn-ai-block strong {{
    color: #D8B4FE;
    font-weight: 600;
}}
.gn-clean-note {{
    font-size: 0.84rem;
    color: #D8B4FE;
    background: rgba(168, 85, 247, {surface_tint:.3f});
    border: 1px solid rgba(192, 132, 252, 0.20);
    padding: 0.45rem 0.8rem;
    border-radius: 14px;
    margin-bottom: 0.65rem;
}}
.gn-mem-card {{
    background: rgba(168, 85, 247, {surface_tint:.3f});
    border: 1px solid rgba(192, 132, 252, 0.18);
    border-radius: 14px;
    padding: 0.6rem 0.8rem;
    margin-bottom: 0.5rem;
    color: #EFEAF6;
    font-size: 0.82rem;
    line-height: 1.42;
}}
.gn-mem-empty {{
    color: #9F95B0;
    font-size: 0.82rem;
    line-height: 1.45;
    padding-bottom: 0.5rem;
}}
@keyframes gnDot {{
    0%, 80%, 100% {{ opacity: 0.25; transform: scale(0.85); }}
    40% {{ opacity: 1; transform: scale(1); }}
}}
.gn-thinking {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    color: #D8B4FE;
    font-size: 0.92rem;
    padding: 0.45rem 0 1rem 0;
}}
.gn-dot {{
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #C084FC;
    display: inline-block;
    animation: gnDot 1.2s infinite ease-in-out;
}}
.gn-dot:nth-child(2) {{ animation-delay: 0.2s; }}
.gn-dot:nth-child(3) {{ animation-delay: 0.4s; }}
div[data-testid="stChatInput"] {{
    background: #130F1B;
    border: 1px solid rgba(192, 132, 252, 0.22);
    border-radius: 28px;
    padding: 0.25rem 0.55rem;
}}
div[data-testid="stChatInput"]:focus-within {{
    border-color: #C084FC;
    box-shadow: 0 0 0 2px rgba(168, 85, 247, {top_glow});
}}
div[data-testid="stChatInput"] textarea {{
    color: #F6F2FC;
    font-size: 0.95rem;
}}
div[data-testid="stTextInput"] input {{
    background: #120E1A;
    border: 1px solid rgba(192, 132, 252, 0.20);
    border-radius: 14px;
    color: #EFEAF6;
    font-size: 0.85rem;
}}
div[data-testid="stTextInput"] input:focus {{
    border-color: #C084FC;
}}
.stButton > button, .stFormSubmitButton > button {{
    background: #181224;
    border: 1px solid rgba(192, 132, 252, 0.24);
    color: #EFEAF6;
    border-radius: 14px;
    font-size: 0.82rem;
}}
.stButton > button:hover, .stFormSubmitButton > button:hover {{
    background: rgba(168, 85, 247, 0.22);
    border-color: #C084FC;
    color: #FFFFFF;
}}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    '<div class="gn-topbar"><div class="gn-logo">G</div><div class="gn-title">Gravity Note</div></div>',
    unsafe_allow_html=True,
)

for msg in st.session_state["messages"]:
    render_turn(msg)

live_box = st.empty()
prompt = st.chat_input("Ask anything")

if prompt and prompt.strip():
    user_text = prompt.strip()
    with live_box.container():
        st.markdown(
            '<div class="gn-user-row"><div class="gn-user-pill">'
            + safe_html(user_text)
            + "</div></div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="gn-thinking">'
            '<span class="gn-dot"></span>'
            '<span class="gn-dot"></span>'
            '<span class="gn-dot"></span>'
            "<span>Thinking</span>"
            "</div>",
            unsafe_allow_html=True,
        )
    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing in Streamlit Secrets.")
        client = genai.Client(api_key=api_key)
        mem_text = "; ".join(st.session_state["memory"][-10:])
        rules_parts = [
            "You are Gravity Note. Reply in a calm, clean, direct conversational style like AI Mode.",
            "Match the user language (English, Roman Urdu, or Urdu).",
            "Saved memory: " + (mem_text if mem_text else "None") + ".",
            "Return ONLY a valid JSON object with keys: lead, points, followup, clean_english, memory_point.",
            "lead: crisp 1-sentence direct opening reply with key words wrapped in double asterisks.",
            "points: list of 0 to 3 short bullet strings only when useful, otherwise empty list.",
            "followup: one short natural follow-up sentence or question.",
            "clean_english: corrected English sentence ONLY if user wrote English with mistakes, else empty string.",
            "memory_point: one short important point (max 10 words) if worth remembering, else empty string.",
        ]
        rules = " ".join(rules_parts)
        history = "\n".join(
            "User: " + m["user"] + " | Assistant: " + str(m["reply"].get("lead", ""))
            for m in st.session_state["messages"][-6:]
        )
        payload = (history + "\nUser: " + user_text) if history else user_text
        resp = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=payload,
            config=types.GenerateContentConfig(
                system_instruction=rules,
                response_mime_type="application/json",
            ),
        )
        parsed = parse_reply(resp.text or "")
        mem_point = str(parsed.get("memory_point", "")).strip()
        if mem_point and mem_point not in st.session_state["memory"]:
            st.session_state["memory"].append(mem_point)
        live_box.empty()
        st.session_state["messages"].append({"user": user_text, "reply": parsed})
        st.rerun()
    except Exception as exc:
        live_box.empty()
        st.error("Error: " + str(exc))
