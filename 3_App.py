"""
pages/1b_Choose_Username.py — Nexus Excel AI v5.0 · Choose Username
Shown once after a new user successfully authenticates with a valid email.
"""

import streamlit as st
import sys, os, re, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from database import save_username, is_account_expired
from styles import GLOBAL_CSS

st.set_page_config(
    page_title="Nexus Excel AI — Choose Username",
    page_icon="🪪",
    layout="centered",
    initial_sidebar_state="collapsed",
)
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
st.markdown("""
<style>
.un-wrap  { max-width: 500px; margin: 4rem auto; animation: fadeUp 0.35s ease both; }
.un-card  {
    background: var(--bg-card);
    border: 1px solid var(--accent);
    border-radius: 16px;
    padding: 2.5rem 2rem 2rem;
    box-shadow: 0 8px 40px #00d4aa15;
    text-align: center;
}
.un-avatar {
    font-size: 3.2rem;
    margin-bottom: 0.75rem;
}
.un-title {
    font-family: var(--font-mono);
    font-size: 1.25rem;
    color: var(--accent);
    margin-bottom: 0.35rem;
}
.un-sub {
    color: var(--text-muted);
    font-size: 0.9rem;
    line-height: 1.6;
    margin-bottom: 1.5rem;
}
.un-rules {
    text-align: left;
    margin: 0.5rem 0 1.25rem;
    padding: 0;
    list-style: none;
}
.un-rules li {
    font-size: 0.8rem;
    color: var(--text-muted);
    padding: 0.2rem 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.un-rules li span { color: var(--accent); font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ── Guard: must be logged in ──────────────────────────────────
if "email" not in st.session_state or not st.session_state.get("email"):
    st.switch_page("Home.py")

email = st.session_state["email"]
user  = st.session_state.get("user", {})

# ── Guard: if username already chosen, skip this page ─────────
if st.session_state.get("username") or user.get("username"):
    chosen = st.session_state.get("username") or user.get("username")
    st.session_state["username"] = chosen
    # Route paid users straight to the app
    if user.get("has_payment_on_file") and not is_account_expired(user):
        st.switch_page("pages/3_App.py")
    else:
        st.switch_page("pages/1_Start_Trial.py")

# ── UI ────────────────────────────────────────────────────────
st.markdown('<div class="un-wrap">', unsafe_allow_html=True)
st.markdown("""
<div class="un-card">
    <div class="un-avatar">🪪</div>
    <div class="un-title">Pick your username</div>
    <div class="un-sub">
        This is the name Nexus will use to greet you.<br>
        You can only set it once, so choose wisely!
    </div>
    <ul class="un-rules">
        <li><span>•</span> 3 – 20 characters</li>
        <li><span>•</span> Letters, numbers, underscores & hyphens only</li>
        <li><span>•</span> No spaces or special characters</li>
        <li><span>•</span> Cannot be changed later</li>
    </ul>
</div>
""", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)  # close card inside wrap

st.markdown("<br>", unsafe_allow_html=True)

username_input = st.text_input(
    "Username",
    placeholder="e.g. data_wizard_99",
    max_chars=20,
    key="un_input",
)

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_\-]{3,20}$")

st.markdown('<div class="cta-btn">', unsafe_allow_html=True)
confirm_btn = st.button("Confirm username  →", use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

if confirm_btn:
    raw = username_input.strip()

    if not raw:
        st.error("⚠️ Please enter a username.")
    elif not USERNAME_RE.match(raw):
        st.error("⚠️ Username must be 3–20 characters using only letters, numbers, _ or -.")
    else:
        with st.spinner("Saving your username…"):
            ok = save_username(email, raw)

        if not ok:
            st.error("❌ Could not save username. Please try again.")
        else:
            st.session_state["username"] = raw
            if isinstance(user, dict):
                user["username"] = raw
                st.session_state["user"] = user

            st.success(f"✅ Welcome, **{raw}**! Redirecting…")
            time.sleep(0.8)

            # Paid & active → go straight to the AI
            if user.get("has_payment_on_file") and not is_account_expired(user):
                st.switch_page("pages/3_App.py")
            else:
                st.switch_page("pages/1_Start_Trial.py")

st.markdown('<br>', unsafe_allow_html=True)
if st.button("← Use a different email", use_container_width=True):
    st.session_state.clear()
    st.switch_page("Home.py")

st.markdown('</div>', unsafe_allow_html=True)  # close un-wrap
