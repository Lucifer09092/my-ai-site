from collections import deque
import json
import re
import sqlite3
import time
import uuid
import streamlit as st
from google import genai
from google.genai import types

DB_PATH = "gravity_note.db"
MAX_PROMPT_CHARS = 1200
MAX_MEMORY_CHARS = 160
MAX_HISTORY_TURNS = 6
RATE_LIMIT_MAX = 8
RATE_LIMIT_WINDOW_SEC = 60

st.set_page_config(
    page_title="Gravity Note",
    page_icon="G",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def get_rate_buckets() -> dict:
    return {}


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute(
            "CREATE TABLE IF NOT EXISTS sessions ("
            "id TEXT PRIMARY KEY, "
            "created_at REAL NOT NULL"
            ");"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS messages ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "session_id TEXT NOT NULL, "
            "user_text TEXT NOT NULL, "
            "reply_json TEXT NOT NULL, "
            "latency_ms INTEGER DEFAULT 0, "
            "created_at REAL NOT NULL, "
            "FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE"
            ");"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS memory_points ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "session_id TEXT NOT NULL, "
            "point_text TEXT NOT NULL, "
            "created_at REAL NOT NULL, "
            "UNIQUE(session_id, point_text), "
            "FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE"
            ");"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_messages_session "
            "ON messages(session_id, id);"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_memory_session "
            "ON memory_points(session_id, id);"
        )


def ensure_session(session_id: str) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO sessions (id, created_at) VALUES (?, ?);",
            (session_id, time.time()),
        )


def load_messages(session_id: str) -> list:
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT user_text, reply_json, latency_ms FROM messages "
            "WHERE session_id = ? ORDER BY id ASC;",
            (session_id,),
        ).fetchall()
    items = []
    for user_text, reply_json, latency_ms in rows:
        try:
            reply_obj = json.loads(reply_json)
            if not isinstance(reply_obj, dict):
                reply_obj = parse_reply(str(reply_json))
        except json.JSONDecodeError:
            reply_obj = parse_reply(str(reply_json))
        items.append(
            {"user": user_text, "reply": reply_obj, "latency_ms": latency_ms or 0}
        )
    return items


def save_message(session_id: str, user_text: str, reply: dict, latency_ms: int) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO messages (session_id, user_text, reply_json, latency_ms, created_at) "
            "VALUES (?, ?, ?, ?, ?);",
            (session_id, user_text, json.dumps(reply, ensure_ascii=False), latency_ms, time.time()),
        )


def clear_messages(session_id: str) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM messages WHERE session_id = ?;", (session_id,))


def load_memory(session_id: str) -> list:
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT point_text FROM memory_points "
            "WHERE session_id = ? ORDER BY id DESC LIMIT 12;",
            (session_id,),
        ).fetchall()
    return [row[0] for row in reversed(rows)]


def save_memory_point(session_id: str, point: str) -> bool:
    cleaned = re.sub(r"\s+", " ", str(point or "")).strip()[:MAX_MEMORY_CHARS]
    if not cleaned:
        return False
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO memory_points (session_id, point_text, created_at) "
            "VALUES (?, ?, ?);",
            (session_id, cleaned, time.time()),
        )
        return cur.rowcount > 0


def clear_memory(session_id: str) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM memory_points WHERE session_id = ?;", (session_id,))


def check_rate_limit(session_id: str) -> tuple:
    buckets = get_rate_buckets()
    now = time.monotonic()
    bucket = buckets.setdefault(session_id, deque())
    while bucket and (now - bucket[0]) > RATE_LIMIT_WINDOW_SEC:
        bucket.popleft()
    if len(bucket) >= RATE_LIMIT_MAX:
        wait_sec = max(1, int(RATE_LIMIT_WINDOW_SEC - (now - bucket[0])) + 1)
        return False, wait_sec
    bucket.append(now)
    return True, 0


def run_middleware(raw_text: str, last_user_text: str) -> tuple:
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", str(raw_text or ""))
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if not cleaned:
        return "", "Khali message send nahi ho sakta."
    if len(cleaned) > MAX_PROMPT_CHARS:
        cleaned = cleaned[:MAX_PROMPT_CHARS].rstrip()
    if last_user_text and cleaned.lower() == last_user_text.lower():
        return "", "Yeh sawal abhi bheja tha — thoda alag likh kar try karo."
    return cleaned, ""


def safe_html(text: str) -> str:
    esc = (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)


def parse_reply(raw: str) -> dict:
    cleaned = str(raw or "").strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
            if isinstance(data, dict):
                pts = data.get("points")
                if not isinstance(pts, list):
                    pts = []
                return {
                    "lead": str(data.get("lead") or "").strip(),
                    "followup": str(data.get("followup") or "").strip(),
                    "points": [str(p).strip() for p in pts if str(p).strip()][:3],
                    "clean_english": str(data.get("clean_english") or "").strip(),
                    "memory_point": str(data.get("memory_point") or "").strip(),
                }
        except json.JSONDecodeError:
            pass
    fallback = cleaned[:260] if cleaned else "Abhi response khali aaya — dobara try karo."
    return {
        "lead": fallback,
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


init_db()
if "session_id" not in st.session_state:
    st.session_state["session_id"] = uuid.uuid4().hex
sid = st.session_state["session_id"]
ensure_session(sid)

messages = load_messages(sid)
memory = load_memory(sid)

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
    if memory:
        for idx, item in enumerate(memory, start=1):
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
            max_chars=MAX_MEMORY_CHARS,
            label_visibility="collapsed",
        )
        if st.form_submit_button("Save", use_container_width=True):
            if save_memory_point(sid, new_note):
                st.rerun()
    st.markdown("---")
    c1, c2 = st.columns(2)
    if c1.button("New chat", use_container_width=True):
        clear_messages(sid)
        st.rerun()
    if c2.button("Clear memory", use_container_width=True):
        clear_memory(sid)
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
