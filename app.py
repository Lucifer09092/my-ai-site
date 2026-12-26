code = '''import json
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
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0;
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
        padding-top: 2rem;
        padding-bottom: 6rem;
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
        padding: 1.4rem 0 1.2rem 0;
    }
    .gn-orbit {
        position: relative;
        width: 84px;
        height: 84px;
        margin: 0 auto 0.95rem auto;
        border-radius: 50%;
        border: 1px solid rgba(192, 132, 252, 0.35);
        box-shadow: 0 0 34px rgba(168, 85, 247, 0.25), inset 0 0 22px rgba(168, 85, 247, 0.14);
        animation: spinOrbit 11s linear infinite;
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
        box-shadow: 0 0 14px #A855F7;
        transform: translateX(-50%);
    }
    .gn-core {
        position: absolute;
        inset: 29px;
        border-radius: 50%;
        background: radial-gradient(circle, #F5E8FF 0%, #A855F7 65%, transparent 100%);
        animation: pulseCore 3.2s ease-in-out infinite;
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
    return re.sub(r"\\*\\*(.+?)\\*\\*", r"<strong>\\1</strong>", safe)


def parse_reply(raw: str) -> dict:
    cleaned = raw.strip()
    match = re.search(r"\\{.*\\}", cleaned, re.DOTALL)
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


starter = None
if not st.session_state["cards"]:
    st.markdown(
        """
        <div class="gn-stage">
            <div class="gn-orbit"><div class="gn-core"></div></div>
            <h1>Gravity Note</h1>
            <p>Drop a thought. See the mood, not a wall of text.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    if c1.button("🌙 Quietly drained", use_container_width=True):
        starter = "I keep smiling around everyone, honestly I feel drained."
    if c2.button("💌 Miss someone calmly", use_container_width=True):
        starter = "Write one short, real line to someone I miss without sounding desperate."
    if c3.button("✨ Fix English + spark", use_container_width=True):
        starter = "i feel like time move fast when i talk to u, why brain feel that way"

for item in st.session_state["cards"]:
    st.markdown(
        f'<div class="gn-user-bubble">{format_bold(item["user"])}</div>',
        unsafe_allow_html=True,
    )
    d = item["reply"]
    try:
        pull = max(10, min(100, int(d.get("pull", 65))))
    except (TypeError, ValueError):
        pull = 65
    clean_line = str(d.get("clean_english", "")).strip()
    clean_html = (
        f'<div class="gn-clean">Clean phrasing: {format_bold(clean_line)}</div>'
        if clean_line
        else ""
    )
    points_html = "".join(
        f"<li>{format_bold(pt)}</li>" for pt in (d.get("points") or [])[:3]
    )
    list_html = f'<ul class="gn-list">{points_html}</ul>' if points_html else ""
    note_text = str(d.get("note", "")).strip()
    note_html = (
        f'<div class="gn-quote">{format_bold(note_text)}</div>' if note_text else ""
    )

    st.markdown(
        f"""
        <div class="gn-card">
            <div class="gn-top">
                <span class="gn-chip">{format_bold(d.get("mood", "✦ Signal"))}</span>
                <span class="gn-score">Gravity pull · {pull}%</span>
            </div>
            <div class="gn-meter"><div class="gn-fill" style="width: {pull}%;"></div></div>
            {clean_html}
            <div class="gn-head">{format_bold(d.get("headline", ""))}</div>
            {list_html}
            {note_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

prompt = st.chat_input("Say it in 1 line...") or starter

if prompt:
    st.markdown(
        f'<div class="gn-user-bubble">{format_bold(prompt)}</div>',
        unsafe_allow_html=True,
    )
    think_slot = st.empty()
    think_slot.markdown(
        """
        <div class="gn-thinking">
            <div class="gn-well">
                <div class="gn-ring-a"></div>
                <div class="gn-ring-b"></div>
                <div class="gn-singularity"></div>
            </div>
            <div class="gn-think-label">
                Reading gravity &amp; tone
                <span class="gn-bars"><span></span><span></span><span></span><span></span></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    system_rules = (
        f"You are Gravity Note (mode: {mode}). Never write long walls of text. "
        "Match the user's language (English, Roman Urdu, or Urdu) and emotional energy immediately. "
        "Return ONLY valid JSON with these exact keys: "
        '{"mood": "1 emoji + 1-2 word mood label", '
        '"pull": integer 15 to 98 for emotional weight, '
        '"clean_english": "corrected English sentence ONLY if the user wrote English with spelling/grammar mistakes, otherwise empty string", '
        '"headline": "one punchy, warm opening sentence (max 18 words) that names what they really feel or ask", '
        '"points": ["2 or 3 ultra-short bullet lines, max 14 words each; wrap only 1-2 key words in **double asterisks**"], '
        '"note": "one sendable line or takeaway (max 18 words), or empty string"}.'
    )

    recent_lines = []
    for c in st.session_state["cards"][-5:]:
        recent_lines.append("user: " + c["user"] + " | assistant: " + c["reply"].get("headline", ""))
    recent = "\\n".join(recent_lines)
    full_input = (recent + "\\nuser: " + prompt) if recent else prompt

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=full_input,
        config=types.GenerateContentConfig(
            system_instruction=system_rules,
            response_mime_type="application/json",
        ),
    )
    parsed = parse_reply(response.text or "")
    think_slot.empty()

    st.session_state["cards"].append({"user": prompt, "reply": parsed})
    st.rerun()
'''
compile(code, "app.py", "exec")
print("OK", len(code.splitlines()))
