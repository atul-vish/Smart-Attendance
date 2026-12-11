import os
import re
from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st

from database import attendance_db, join_service
from database.config import supabase
from ui_theme import ACCENTS, LOCAL_TZ, LOW_ATTENDANCE, TINTS, brand_html, empty_state, esc, heading

# ============================================================
# SETTINGS
# ============================================================

LOGIN_PAGE = "pages/teacher.py"  # page that holds the teacher login form
MAX_RECORD_ROWS = 200  # rows drawn in the Records table


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Dashboard | Smart Attendance",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# CSS
#
# Kept flush-left on purpose: Streamlit runs this through Markdown
# first, and 4+ leading spaces would turn lines into a code block.
# ============================================================

CSS = """
<style>
#MainMenu, header, footer, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {
display: none !important;
}
.stApp {
min-height: 100vh;
background: linear-gradient(135deg, #7772F2 0%, #625BEF 48%, #4B46DF 100%);
overflow-x: hidden;
font-family: Arial, Helvetica, sans-serif;
}
.block-container {
max-width: 1200px !important;
padding: 24px 8% 40px 8% !important;
}
.bg-left {
position: fixed;
width: 270px;
height: 270px;
top: -105px;
left: -60px;
border-radius: 50%;
background: rgba(255,255,255,0.10);
pointer-events: none;
z-index: 0;
}
.bg-right {
position: fixed;
width: 245px;
height: 245px;
right: -65px;
bottom: 20px;
border-radius: 50%;
background: rgba(255,255,255,0.09);
pointer-events: none;
z-index: 0;
}
.brand {
display: flex;
align-items: center;
gap: 12px;
}
.brand-logo {
width: 62px;
height: 62px;
border-radius: 18px;
background: #FFCA3D;
display: flex;
align-items: center;
justify-content: center;
font-size: 31px;
box-shadow: 0 10px 25px rgba(0,0,0,0.14);
}
.brand-text {
color: #FFFFFF;
font-family: Arial, Helvetica, sans-serif;
font-size: 27px;
line-height: 0.82;
font-weight: 900;
letter-spacing: -1px;
}
.brand-text span {
display: block;
}
div.st-key-logout_wrap, div.st-key-dl_wrap {
display: flex !important;
flex-direction: column !important;
align-items: flex-end !important;
}
div.st-key-logout_wrap div.stButton {
width: auto !important;
}
div.st-key-logout_wrap div.stButton > button {
height: 46px !important;
min-height: 46px !important;
padding: 0 30px !important;
border-radius: 25px !important;
background: #FF6960 !important;
}
div.st-key-logout_wrap div.stButton > button:hover {
background: #ED5951 !important;
box-shadow: 0 9px 20px rgba(255,105,96,0.30) !important;
}
div.st-key-attend_wrap {
display: flex !important;
flex-direction: column !important;
align-items: flex-end !important;
}
div.st-key-attend_wrap div.stButton {
width: auto !important;
}
div.st-key-attend_wrap div.stButton > button {
height: 46px !important;
min-height: 46px !important;
padding: 0 26px !important;
white-space: nowrap !important;
border-radius: 999px !important;
border: none !important;
background: #FFCA3D !important;
box-shadow: 0 6px 16px rgba(255,202,61,0.35) !important;
}
div.st-key-attend_wrap div.stButton > button, div.st-key-attend_wrap div.stButton > button p {
color: #29273F !important;
font-weight: 800 !important;
}
div.st-key-attend_wrap div.stButton > button:hover {
background: #FFD25E !important;
}
.note {
margin-top: 14px;
padding: 9px 12px;
border-radius: 12px;
font-size: 13px;
font-weight: 700;
}
.note.ok {
background: #EDEBFF;
color: #4D45DF;
}
.note.no {
background: #FFE9E7;
color: #E5483F;
}
.note.idle {
background: #F1EFFF;
color: #68667E;
}
.hero {
margin: 30px 0 24px 0;
}
.hero-chip {
display: inline-block;
padding: 7px 14px;
border-radius: 999px;
background: rgba(255,255,255,0.16);
color: #FFFFFF;
font-size: 13px;
font-weight: 700;
margin-bottom: 12px;
}
.hero-title {
color: #FFFFFF;
font-size: 42px;
font-weight: 900;
line-height: 1.05;
letter-spacing: -1.5px;
text-shadow: 0 5px 18px rgba(0,0,0,0.10);
}
.hero-sub {
color: rgba(255,255,255,0.85);
font-size: 15px;
margin-top: 10px;
}
.stats {
display: grid;
grid-template-columns: repeat(4, 1fr);
gap: 18px;
margin-bottom: 28px;
}
.stat {
background: rgba(249,248,255,0.98);
border-radius: 24px;
padding: 22px 24px;
display: flex;
align-items: center;
justify-content: space-between;
box-shadow: 0 20px 45px rgba(32,29,115,0.22);
transition: transform 0.22s ease;
}
.stat:hover {
transform: translateY(-4px);
}
.stat-label {
color: #68667E;
font-size: 13px;
font-weight: 700;
}
.stat-value {
color: #29273F;
font-size: 36px;
font-weight: 900;
letter-spacing: -1px;
line-height: 1;
margin-top: 8px;
}
.stat-chip {
width: 54px;
height: 54px;
border-radius: 16px;
display: flex;
align-items: center;
justify-content: center;
font-size: 26px;
}
.ring {
width: 64px;
height: 64px;
border-radius: 50%;
background: conic-gradient(#4D45DF calc(var(--p) * 1%), #E9E7FB 0);
display: grid;
place-items: center;
position: relative;
}
.ring::before {
content: "";
position: absolute;
inset: 7px;
border-radius: 50%;
background: #F9F8FF;
}
.ring span {
position: relative;
font-size: 13px;
font-weight: 900;
color: #29273F;
}
div[data-baseweb="tab-list"], div[role="tablist"] {
gap: 6px !important;
background: rgba(255,255,255,0.14) !important;
padding: 6px !important;
border-radius: 999px !important;
width: fit-content !important;
border: none !important;
box-shadow: none !important;
}
div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"], div.react-aria-SelectionIndicator {
display: none !important;
}
[role="tab"] {
height: 42px !important;
padding: 0 22px !important;
border-radius: 999px !important;
background: transparent !important;
color: rgba(255,255,255,0.92) !important;
display: flex !important;
align-items: center !important;
border: none !important;
box-shadow: none !important;
}
[role="tab"] p {
color: inherit !important;
font-size: 15px;
font-weight: 800;
}
[role="tab"][aria-selected="true"] {
background: #FFFFFF !important;
color: #4D45DF !important;
box-shadow: 0 8px 18px rgba(32,29,115,0.20) !important;
}
div[data-baseweb="tab-panel"], div[role="tabpanel"] {
padding-top: 22px;
}
div[class*="st-key-card_"] {
background: rgba(249,248,255,0.98);
border-radius: 27px;
padding: 26px 30px;
box-shadow: 0 20px 45px rgba(32,29,115,0.22);
}
div.st-key-card_guard {
max-width: 520px;
margin: 60px auto 0 auto;
}
.sec-head {
margin-bottom: 14px;
}
.sec-title {
color: #29273F;
font-size: 20px;
font-weight: 900;
letter-spacing: -0.5px;
}
.sec-sub {
color: #68667E;
font-size: 13px;
margin-top: 4px;
}
.sec-head.light {
margin-top: 8px;
}
.sec-head.light .sec-title {
color: #FFFFFF;
}
.sec-head.light .sec-sub {
color: rgba(255,255,255,0.80);
}
.filter-label {
color: #29273F;
font-size: 15px;
font-weight: 800;
}
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, label[data-testid="stWidgetLabel"] p {
color: #29273F !important;
}
[data-testid="stWidgetLabel"] p {
font-size: 14px !important;
font-weight: 700 !important;
}
div[data-testid="stTextInput"] input::placeholder {
color: #8C8AA3 !important;
opacity: 1 !important;
}
div[data-testid="stTextInput"] input {
width: 100% !important;
height: 48px !important;
box-sizing: border-box !important;
border: 1px solid rgba(80,78,105,0.22) !important;
border-radius: 12px !important;
background: #FFFFFF !important;
color: #29273F !important;
font-size: 15px !important;
padding: 0 16px !important;
}
div[data-testid="stTextInput"] input:focus {
border: 1.5px solid #5D56EC !important;
box-shadow: 0 0 0 3px rgba(93,86,236,0.10) !important;
}
div[data-baseweb="select"] > div {
background: #FFFFFF !important;
border: 1px solid rgba(80,78,105,0.22) !important;
border-radius: 12px !important;
min-height: 48px !important;
}
div[data-baseweb="select"] > div * {
color: #29273F;
}
div[data-baseweb="select"] svg {
fill: #29273F;
}
span[data-baseweb="tag"] {
background: #4D45DF !important;
border-radius: 8px !important;
}
span[data-baseweb="tag"], span[data-baseweb="tag"] * {
color: #FFFFFF !important;
}
span[data-baseweb="tag"] svg {
fill: #FFFFFF !important;
}
div[data-testid="stForm"] {
border: none !important;
padding: 0 !important;
background: transparent !important;
}
div[data-testid="stAlert"] {
border-radius: 14px !important;
}
div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
width: 100% !important;
height: 50px !important;
min-height: 50px !important;
border: none !important;
border-radius: 14px !important;
background: #4D45DF !important;
color: #FFFFFF !important;
font-family: Arial, Helvetica, sans-serif !important;
font-size: 15px !important;
font-weight: 800 !important;
transition: transform 0.22s ease, box-shadow 0.22s ease, background 0.22s ease !important;
}
div.stButton > button p, div[data-testid="stFormSubmitButton"] > button p {
color: #FFFFFF !important;
font-weight: 800 !important;
}
div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
background: #4038CE !important;
transform: translateY(-2px) !important;
box-shadow: 0 9px 20px rgba(77,69,223,0.30) !important;
}
div[data-testid="stDownloadButton"] > button {
height: 46px !important;
padding: 0 22px !important;
border: none !important;
border-radius: 14px !important;
background: #FFCA3D !important;
color: #29273F !important;
font-weight: 800 !important;
}
div[data-testid="stDownloadButton"] > button p {
color: #29273F !important;
font-weight: 800 !important;
}
div[data-testid="stDownloadButton"] > button:hover {
background: #F5BC22 !important;
transform: translateY(-2px) !important;
box-shadow: 0 9px 20px rgba(255,202,61,0.35) !important;
}
.tbl-wrap {
max-height: 430px;
overflow: auto;
border-radius: 16px;
border: 1px solid #ECEAFB;
}
.tbl {
width: 100%;
border-collapse: collapse;
font-size: 14px;
color: #29273F;
}
.tbl th {
position: sticky;
top: 0;
background: #F1EFFF;
color: #68667E;
text-align: left;
font-size: 12px;
letter-spacing: 0.6px;
text-transform: uppercase;
padding: 12px 16px;
font-weight: 800;
}
.tbl td {
padding: 12px 16px;
border-top: 1px solid #F0EEFB;
vertical-align: middle;
background: #FFFFFF;
}
.tbl tr:hover td {
background: #FAF9FF;
}
.who {
display: flex;
align-items: center;
gap: 10px;
font-weight: 700;
}
.av {
width: 34px;
height: 34px;
border-radius: 50%;
display: inline-flex;
align-items: center;
justify-content: center;
font-weight: 900;
font-size: 14px;
flex: none;
}
.pct {
display: flex;
align-items: center;
gap: 12px;
min-width: 180px;
}
.track {
flex: 1;
height: 9px;
border-radius: 99px;
background: #ECEAFB;
overflow: hidden;
}
.fill {
height: 100%;
border-radius: 99px;
}
.chip {
display: inline-block;
padding: 5px 12px;
border-radius: 99px;
font-size: 12px;
font-weight: 800;
}
.chip.ok {
background: #EDEBFF;
color: #4D45DF;
}
.chip.no {
background: #FFE9E7;
color: #E5483F;
}
.alerts {
max-height: 300px;
overflow: auto;
display: flex;
flex-direction: column;
gap: 10px;
}
.alert-row {
display: flex;
align-items: center;
gap: 10px;
padding: 10px 12px;
border-radius: 14px;
background: #FFF5F4;
}
.alert-name {
flex: 1;
color: #29273F;
font-weight: 700;
font-size: 14px;
}
.allgood {
padding: 22px 12px;
border-radius: 16px;
background: #EDEBFF;
color: #4D45DF;
font-weight: 800;
text-align: center;
}
.subs {
display: grid;
grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
gap: 18px;
margin-bottom: 8px;
}
.sub {
background: rgba(249,248,255,0.98);
border-radius: 24px;
padding: 22px;
border-top: 6px solid var(--accent);
box-shadow: 0 20px 45px rgba(32,29,115,0.22);
transition: transform 0.22s ease;
}
.sub:hover {
transform: translateY(-4px);
}
.sub-top {
display: flex;
justify-content: space-between;
align-items: center;
}
.sub-code {
padding: 5px 12px;
border-radius: 99px;
font-size: 12px;
font-weight: 900;
}
.sub-sec {
color: #68667E;
font-size: 12px;
font-weight: 700;
}
.sub-name {
color: #29273F;
font-size: 19px;
font-weight: 900;
letter-spacing: -0.4px;
line-height: 1.2;
margin: 14px 0 4px 0;
}
.sub-meta {
color: #68667E;
font-size: 13px;
}
.sub-foot {
margin-top: 16px;
}
.sub-foot .pct {
min-width: 0;
}
.empty {
text-align: center;
padding: 26px 10px;
}
.empty-icon {
font-size: 42px;
}
.empty-title {
color: #29273F;
font-size: 18px;
font-weight: 900;
margin-top: 8px;
}
.empty-text {
color: #68667E;
font-size: 14px;
margin-top: 6px;
}
.auth-footer {
margin-top: 28px;
color: rgba(255,255,255,0.68);
font-family: Arial, Helvetica, sans-serif;
font-size: 14px;
text-align: center;
}
.heart {
color: #FFAAA5;
}
@media (max-width: 900px) {
.stats {
grid-template-columns: repeat(2, 1fr);
}
.hero-title {
font-size: 34px;
}
}
@media (max-width: 520px) {
.stats {
grid-template-columns: 1fr;
}
.block-container {
padding-left: 5% !important;
padding-right: 5% !important;
}
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

st.html('<div class="bg-left"></div><div class="bg-right"></div>')

# ============================================================
# HTML HELPERS (every user-supplied string goes through esc())
# ============================================================


def stats_html(n_subjects, n_students, n_records, pct):
    cards = [
        ("Subjects", n_subjects, "📚", "#EDEBFF"),
        ("Enrolled students", n_students, "🧑‍🎓", "#FFE9E7"),
        ("Attendance records", n_records, "🗂️", "#FFF3CC"),
    ]
    out = ""
    for label, value, icon, bg in cards:
        out += (
            f'<div class="stat"><div><div class="stat-label">{label}</div>'
            f'<div class="stat-value">{value}</div></div>'
            f'<div class="stat-chip" style="background:{bg}">{icon}</div></div>'
        )
    out += (
        f'<div class="stat"><div><div class="stat-label">Overall attendance</div>'
        f'<div class="stat-value">{pct:.1f}%</div></div>'
        f'<div class="ring" style="--p:{pct:.1f}"><span>{pct:.0f}%</span></div></div>'
    )
    return f'<div class="stats">{out}</div>'


def student_table_html(df):
    rows = []
    for i, r in enumerate(df.itertuples(index=False)):
        bg, fg = TINTS[i % 3]
        bar = "#FF6960" if r.pct < LOW_ATTENDANCE else "#4D45DF"
        width = max(0, min(100, r.pct))
        initial = esc((r.student or "?")[:1].upper())
        rows.append(
            f'<tr><td><div class="who"><span class="av" style="background:{bg};color:{fg}">{initial}</span>{esc(r.student)}</div></td>'
            f"<td>{int(r.Present)}</td><td>{int(r.Total)}</td>"
            f'<td><div class="pct"><div class="track"><div class="fill" style="width:{width}%;background:{bar}"></div></div>'
            f'<b style="color:{"#D63A31" if bar == "#FF6960" else bar}">{r.pct:.1f}%</b></div></td></tr>'
        )
    return (
        '<div class="tbl-wrap"><table class="tbl"><thead><tr>'
        "<th>Student</th><th>Present</th><th>Total</th><th>Attendance</th>"
        f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def alert_list_html(low_df):
    rows = []
    for i, r in enumerate(low_df.itertuples(index=False)):
        bg, fg = TINTS[1]
        initial = esc((r.student or "?")[:1].upper())
        rows.append(
            f'<div class="alert-row"><span class="av" style="background:{bg};color:{fg}">{initial}</span>'
            f'<span class="alert-name">{esc(r.student)}</span>'
            f'<span class="chip no">{r.pct:.1f}%</span></div>'
        )
    return f'<div class="alerts">{"".join(rows)}</div>'


def subject_cards_html(subjects, counts, rates):
    cards = []
    for i, s in enumerate(subjects):
        bg, fg = TINTS[i % 3]
        accent = ACCENTS[i % 3]
        n = counts.get(s["subject_id"], 0)
        rate = rates.get(s["subject_id"])
        if rate is None:
            foot = '<div class="sub-meta">No attendance recorded yet</div>'
        else:
            bar = "#FF6960" if rate < LOW_ATTENDANCE else "#4D45DF"
            foot = (
                f'<div class="pct"><div class="track"><div class="fill" style="width:{rate:.1f}%;background:{bar}"></div></div>'
                f'<b style="color:{"#D63A31" if bar == "#FF6960" else bar}">{rate:.0f}%</b></div>'
            )
        plural = "" if n == 1 else "s"
        code = join_service.pretty_code(s.get("join_code"))
        code_html = f'<div class="sub-meta">🔑 Join code <b>{esc(code)}</b></div>' if code else ""
        cards.append(
            f'<div class="sub" style="--accent:{accent}">'
            f'<div class="sub-top"><span class="sub-code" style="background:{bg};color:{fg}">{esc(s["subject_code"])}</span>'
            f'<span class="sub-sec">Section {esc(s.get("section"))}</span></div>'
            f'<div class="sub-name">{esc(s.get("subject_name") or "UNKNOWN")}</div>'
            f'<div class="sub-meta">👥 {n} student{plural}</div>'
            f"{code_html}"
            f'<div class="sub-foot">{foot}</div></div>'
        )
    return f'<div class="subs">{"".join(cards)}</div>'


def records_table_html(df):
    rows = []
    for r in df.itertuples(index=False):
        chip = (
            '<span class="chip ok">Present</span>'
            if r.is_present
            else '<span class="chip no">Absent</span>'
        )
        when = r.timestamp.strftime("%d %b %Y, %I:%M %p")
        rows.append(
            f"<tr><td>{when}</td><td>{esc(r.subject)}</td><td>{esc(r.student)}</td><td>{chip}</td></tr>"
        )
    return (
        '<div class="tbl-wrap"><table class="tbl"><thead><tr>'
        "<th>When</th><th>Subject</th><th>Student</th><th>Status</th>"
        f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


# ============================================================
# LOGIN GUARD (runs before any data is touched)
# ============================================================

if not st.session_state.get("teacher_logged_in"):
    st.html(brand_html())
    with st.container(key="card_guard"):
        empty_state("🔒", "Please log in", "Sign in with your teacher account to open the dashboard.")
        if st.button("Go to Teacher Login", key="guard_login"):
            st.session_state.teacher_auth_mode = "login"
            st.switch_page(LOGIN_PAGE)
    st.stop()

# ============================================================
# DATA HELPERS
# ============================================================


# ============================================================
# LOAD TEACHER + DATA
# ============================================================

try:
    teacher = attendance_db.get_teacher(st.session_state.get("teacher_username", ""))
except Exception as e:
    st.error(f"Could not load your profile: {e}")
    st.stop()

if not teacher:
    st.error("Teacher account not found. Please log in again.")
    if st.button("Back to Login", key="notfound_login"):
        st.session_state.teacher_logged_in = False
        st.switch_page(LOGIN_PAGE)
    st.stop()

teacher_id = teacher["teacher_id"]

try:
    subjects = attendance_db.ensure_join_codes(attendance_db.get_teacher_subjects(teacher_id))
    subject_ids = [s["subject_id"] for s in subjects]
    enrollments = attendance_db.get_enrollments(tuple(subject_ids))
    enrolled_ids = sorted({e["student_id"] for e in enrollments})
    students = attendance_db.get_students(tuple(enrolled_ids))
    logs = attendance_db.get_logs(tuple(subject_ids))
except Exception as e:
    st.error(f"Could not load dashboard data: {e}")
    st.stop()

subject_label = {
    s["subject_id"]: f"{s['subject_code']} - {s.get('subject_name') or 'UNKNOWN'} ({s.get('section')})"
    for s in subjects
}
student_name = {s["student_id"]: s["name"] for s in students}

logs_df = pd.DataFrame(logs)
if not logs_df.empty:
    # Show times in the viewer's own timezone instead of UTC
    logs_df["timestamp"] = pd.to_datetime(logs_df["timestamp"], utc=True).dt.tz_convert(LOCAL_TZ)
    logs_df["date"] = logs_df["timestamp"].dt.date
    logs_df["is_present"] = logs_df["is_present"].fillna(False).astype(bool)
    logs_df["student"] = logs_df["student_id"].map(student_name).fillna("Unknown")
    logs_df["subject"] = logs_df["subject_id"].map(subject_label)

enroll_counts = {}
for e in enrollments:
    enroll_counts[e["subject_id"]] = enroll_counts.get(e["subject_id"], 0) + 1

rate_by_subject = {}
if not logs_df.empty:
    rate_by_subject = (logs_df.groupby("subject_id")["is_present"].mean() * 100).to_dict()

total_records = len(logs_df)
present_records = int(logs_df["is_present"].sum()) if total_records else 0
overall_pct = (present_records / total_records * 100) if total_records else 0.0

# ============================================================
# TOP BAR
# ============================================================

bar_left, bar_mid, bar_right = st.columns([4, 1.5, 1], vertical_alignment="center")

with bar_left:
    st.html(brand_html())

with bar_mid:
    with st.container(key="attend_wrap"):
        if st.button("📷 Take Attendance", key="take_attendance"):
            st.switch_page("pages/take_attendance.py")

with bar_right:
    with st.container(key="logout_wrap"):
        if st.button("Logout", key="logout"):
            for key in ("teacher_logged_in", "teacher_username"):
                st.session_state.pop(key, None)
            st.session_state.teacher_auth_mode = "login"
            st.switch_page(LOGIN_PAGE)

# ============================================================
# HERO + STATS
# ============================================================

st.html(
    f'<div class="hero"><div class="hero-chip">{datetime.now().strftime("%A, %d %b %Y")}</div>'
    f'<div class="hero-title">Welcome back, {esc(teacher["name"])} 👋</div>'
    '<div class="hero-sub">Here is how your classes are doing.</div></div>'
)

st.html(stats_html(len(subjects), len(enrolled_ids), total_records, overall_pct))

flash = st.session_state.pop("flash", None)
if flash:
    st.toast(flash, icon="✅")

# ============================================================
# TABS
# ============================================================

tab_overview, tab_subjects, tab_records = st.tabs(
    ["📊 Overview", "📚 My Subjects", "🗂️ Records"]
)

# ---------------- OVERVIEW ----------------

with tab_overview:
    if not subjects:
        with st.container(key="card_empty_overview"):
            empty_state("📚", "No subjects yet", "Open the My Subjects tab to add your first subject.")
    elif logs_df.empty:
        with st.container(key="card_empty_logs"):
            empty_state("📷", "No attendance recorded yet", "Once a class session is run, the numbers will show up here.")
    else:
        with st.container(key="card_filter"):
            f_left, f_right = st.columns([1, 2], vertical_alignment="center")
            with f_left:
                st.html('<div class="filter-label">Showing attendance for</div>')
            with f_right:
                choice = st.selectbox(
                    "Subject",
                    options=["All subjects"] + list(subject_label.keys()),
                    format_func=lambda x: x if x == "All subjects" else subject_label[x],
                    label_visibility="collapsed",
                )

        view = logs_df if choice == "All subjects" else logs_df[logs_df["subject_id"] == choice]

        per_student = (
            view.groupby("student")["is_present"]
            .agg(Present="sum", Total="count")
            .reset_index()
        )
        per_student["pct"] = (per_student["Present"] / per_student["Total"] * 100).round(1)
        per_student = per_student.sort_values("pct")
        low = per_student[per_student["pct"] < LOW_ATTENDANCE]

        col_chart, col_alert = st.columns([2, 1], gap="medium")

        with col_chart:
            with st.container(key="card_chart"):
                heading("Daily attendance rate", "Share of records marked present, per day")
                daily = (
                    view.groupby("date")["is_present"]
                    .mean()
                    .mul(100)
                    .reset_index(name="rate")
                )
                daily["date"] = pd.to_datetime(daily["date"])
                base = alt.Chart(daily).encode(
                    x=alt.X(
                        "date:T",
                        title=None,
                        axis=alt.Axis(format="%d %b", labelColor="#68667E", grid=False, domain=False, tickSize=0),
                    ),
                    y=alt.Y(
                        "rate:Q",
                        title=None,
                        scale=alt.Scale(domain=[0, 100]),
                        axis=alt.Axis(labelColor="#68667E", gridColor="#EEECFB", domain=False, tickSize=0, format=".0f"),
                    ),
                    tooltip=[
                        alt.Tooltip("date:T", title="Date", format="%d %b %Y"),
                        alt.Tooltip("rate:Q", title="Present %", format=".1f"),
                    ],
                )
                area = base.mark_area(
                    interpolate="monotone",
                    line={"color": "#4D45DF", "strokeWidth": 3},
                    color=alt.Gradient(
                        gradient="linear",
                        stops=[
                            alt.GradientStop(color="rgba(77,69,223,0.35)", offset=0),
                            alt.GradientStop(color="rgba(77,69,223,0.02)", offset=1),
                        ],
                        x1=1,
                        x2=1,
                        y1=1,
                        y2=0,
                    ),
                )
                points = base.mark_circle(color="#4D45DF", size=80, opacity=1)
                chart = (area + points).properties(height=280, background="transparent").configure_view(strokeWidth=0)
                st.altair_chart(chart, theme=None)

        with col_alert:
            with st.container(key="card_alert"):
                heading("Needs attention", f"Students below {LOW_ATTENDANCE}%")
                if low.empty:
                    st.html(f'<div class="allgood">🎉 Everyone is at or above {LOW_ATTENDANCE}%</div>')
                else:
                    st.html(alert_list_html(low))

        with st.container(key="card_students"):
            heading("Student attendance", "Lowest attendance first")
            st.html(student_table_html(per_student))

# ---------------- SUBJECTS ----------------

with tab_subjects:
    col_add, col_enroll = st.columns(2, gap="medium")

    with col_add:
        with st.container(key="card_add"):
            heading("Add a subject", "Create a class you teach")
            with st.form("add_subject", clear_on_submit=True):
                code = st.text_input("Subject code", placeholder="e.g. CS101")
                sname = st.text_input("Subject name", placeholder="e.g. Machine Learning")
                section = st.text_input("Section", value="N/A")
                add_clicked = st.form_submit_button("Add subject")

            if add_clicked:
                if not code.strip():
                    st.error("Subject code is required.")
                else:
                    try:
                        supabase.table("subjects").insert(
                            {
                                "subject_code": code.strip(),
                                "subject_name": sname.strip() or "UNKNOWN",
                                "section": section.strip() or "N/A",
                                "teacher_id": teacher_id,
                            }
                        ).execute()
                        attendance_db.invalidate()
                        st.session_state["flash"] = "Subject added."
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not add subject: {e}")

    with col_enroll:
        with st.container(key="card_enroll"):
            heading("Enroll students", "Add existing students to a subject")
            if not subjects:
                empty_state("📚", "Add a subject first", "Then you can enroll students into it.")
            else:
                target = st.selectbox(
                    "Subject",
                    options=list(subject_label.keys()),
                    format_func=lambda x: subject_label[x],
                    key="enroll_subject",
                )
                try:
                    all_students = attendance_db.get_students()
                except Exception as e:
                    all_students = []
                    st.error(f"Could not load students: {e}")

                already = {e["student_id"] for e in enrollments if e["subject_id"] == target}
                available = {
                    s["student_id"]: s["name"]
                    for s in all_students
                    if s["student_id"] not in already
                }
                picked = st.multiselect(
                    "Students",
                    options=list(available.keys()),
                    format_func=lambda x: available[x],
                    placeholder="Choose students" if available else "No students available",
                )
                if st.button("Enroll selected", key="enroll_btn"):
                    if not picked:
                        st.error("Select at least one student.")
                    else:
                        try:
                            supabase.table("subject_students").insert(
                                [{"subject_id": target, "student_id": sid} for sid in picked]
                            ).execute()
                            attendance_db.invalidate()
                            st.session_state["flash"] = f"Enrolled {len(picked)} student(s)."
                            st.rerun()
                        except Exception as e:
                            st.error(f"Could not enroll students: {e}")

    heading("Your subjects", f"{len(subjects)} in total", light=True)
    if subjects:
        st.html(subject_cards_html(subjects, enroll_counts, rate_by_subject))
    else:
        with st.container(key="card_no_subjects"):
            empty_state("🗒️", "Nothing here yet", "Subjects you add will appear as cards.")

    if subjects:
        join_ready = "join_code" in subjects[0]
        with st.container(key="card_share"):
            heading(
                "Share a join QR",
                "Every subject has its own QR. Students scan it, log in with Face ID and are added to the subject.",
            )
            if not join_ready:
                st.html(
                    '<div class="note no">One-time setup: run this in the Supabase SQL editor, then reload this page.</div>'
                )
                st.code(join_service.MIGRATION_SQL, language="sql")
            else:
                # Public address of the app, set once by the developer (APP_URL env var or
                # .streamlit/secrets.toml). Teachers only see a box while it is not set.
                try:
                    configured_url = os.getenv("APP_URL") or st.secrets.get("APP_URL", "")
                except Exception:
                    configured_url = os.getenv("APP_URL", "")
                s_left, s_right = st.columns(2) if not configured_url else (st.container(), None)
                with s_left:
                    pick = st.selectbox(
                        "Subject",
                        options=list(subject_label.keys()),
                        format_func=lambda x: subject_label[x],
                        key="share_subject",
                    )
                if configured_url:
                    base_url = configured_url
                else:
                    with s_right:
                        st.session_state.setdefault("app_url", "http://localhost:8501")
                        base_url = st.text_input(
                            "App address students will open",
                            key="app_url",
                            help="Not set yet. Developers: set APP_URL once and this box disappears.",
                        )
                st.write("")
                subj = next(s for s in subjects if s["subject_id"] == pick)
                code = subj.get("join_code")
                if not code:
                    st.error("Could not create a join code for this subject. Please reload the page.")
                else:
                    link = join_service.join_url(base_url, code)
                    png = join_service.make_qr_png(
                        link,
                        f"{subj['subject_code']} · {subj.get('subject_name') or 'UNKNOWN'}",
                        f"Section {subj.get('section')} · {teacher['name']}",
                        code,
                    )
                    q_left, q_right = st.columns([1, 1.5], gap="large", vertical_alignment="center")
                    with q_left:
                        st.image(png, width=280)
                    with q_right:
                        st.html(
                            '<div class="filter-label">Join code</div>'
                            f'<div style="font-size:34px;font-weight:800;letter-spacing:3px;color:#4D45DF;margin:2px 0 10px">{esc(join_service.pretty_code(code))}</div>'
                            f'<div class="sub-meta" style="word-break:break-all">🔗 {esc(link)}</div>'
                            '<div class="sub-meta" style="margin-top:8px">Students without a QR scanner can type the code on their dashboard.</div>'
                        )
                        file_stem = re.sub(r"[^A-Za-z0-9]+", "-", f"{subj['subject_code']}-{subj.get('section')}").strip("-")
                        st.download_button(
                            "⬇ Download QR image",
                            png,
                            file_name=f"QR-{file_stem}.png",
                            mime="image/png",
                            key="qr_download",
                        )
                        if st.session_state.get("confirm_regen") == pick:
                            st.html(
                                '<div class="note no">The current QR and code will stop working. '
                                "Students already in the subject stay enrolled.</div>"
                            )
                            c_yes, c_no = st.columns(2)
                            if c_yes.button("Yes, make a new QR", key="regen_yes"):
                                st.session_state.pop("confirm_regen", None)
                                if attendance_db.regenerate_join_code(pick):
                                    st.session_state["flash"] = "New QR created. The old one no longer works."
                                    st.rerun()
                                else:
                                    st.error("Could not create a new code. Please try again.")
                            if c_no.button("Cancel", key="regen_no"):
                                st.session_state.pop("confirm_regen", None)
                                st.rerun()
                        elif st.button("Make a new QR (revoke old one)", key="regen_ask"):
                            st.session_state["confirm_regen"] = pick
                            st.rerun()
                    if join_service.is_local_address(base_url):
                        st.html(
                            '<div class="note idle">⚠️ This address only works on this computer. '
                            "Phones need the deployed app link, or this computer\'s network address (like http://192.168.1.5:8501) on the same Wi-Fi.</div>"
                        )

# ---------------- RECORDS ----------------

with tab_records:
    if logs_df.empty:
        with st.container(key="card_empty_records"):
            empty_state("🗂️", "No attendance records yet", "Records will be listed here as soon as attendance is taken.")
    else:
        table = (
            logs_df[["timestamp", "subject", "student", "is_present"]]
            .copy()
            .sort_values("timestamp", ascending=False)
        )

        export = table.copy()
        export["Status"] = export["is_present"].map({True: "Present", False: "Absent"})
        export["timestamp"] = export["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
        csv_bytes = export[["timestamp", "subject", "student", "Status"]].to_csv(index=False).encode("utf-8")

        with st.container(key="card_records"):
            r_left, r_right = st.columns([3, 1], vertical_alignment="center")
            with r_left:
                heading(
                    "Attendance records",
                    f"Latest {min(len(table), MAX_RECORD_ROWS)} of {len(table)}",
                )
            with r_right:
                with st.container(key="dl_wrap"):
                    st.download_button(
                        "⬇ Export CSV",
                        csv_bytes,
                        file_name="attendance_records.csv",
                        mime="text/csv",
                    )
            st.html(records_table_html(table.head(MAX_RECORD_ROWS)))

# ============================================================
# FOOTER
# ============================================================

st.html('<div class="auth-footer">Smart Attendance <span class="heart">♥</span> for smarter classrooms</div>')
