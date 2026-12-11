from datetime import datetime

import pandas as pd
import streamlit as st

from database import join_service, student_db
from ui_theme import (
    ACCENTS,
    LOCAL_TZ,
    LOW_ATTENDANCE,
    TINTS,
    brand_html,
    empty_state,
    esc,
    footer,
    heading,
    inject_theme,
    stats_html,
)

LOGIN_PAGE = "pages/student.py"  # Face ID login page
MAX_HISTORY_ROWS = 200

# ============================================================
# PAGE CONFIG + THEME
# ============================================================

st.set_page_config(
    page_title="My Attendance | Smart Attendance",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_theme()

# ============================================================
# LOGIN GUARD (before any data is touched)
# ============================================================

if not st.session_state.get("student_logged_in") or st.session_state.get("student_id") is None:
    st.html(brand_html())
    with st.container(key="card_guard"):
        empty_state("🔒", "Please log in", "Use Face ID to open your attendance dashboard.")
        if st.button("Go to Student Login", key="guard_login"):
            st.session_state.student_auth_mode = "login"
            st.switch_page(LOGIN_PAGE)
    st.stop()

student_id = st.session_state.student_id

# ============================================================
# JOIN A SUBJECT (from a scanned QR code or a typed code)
# ============================================================


def try_join(raw_code):
    """-> (css_class, message) for the banner."""
    code = join_service.normalize_code(raw_code)
    if len(code) != join_service.CODE_LENGTH:
        return "no", f"That code isn't valid. Join codes have {join_service.CODE_LENGTH} letters and numbers."
    subject = student_db.get_subject_by_code(code)
    if subject is None:
        return "no", "We couldn't find a subject for that code. Ask your teacher for a fresh QR code."
    label = f"{subject['subject_code']} · {subject.get('subject_name') or 'UNKNOWN'}"
    result = student_db.join_subject(student_id, subject["subject_id"])
    if result == "joined":
        return "ok", f"🎉 You joined {label}."
    if result == "already":
        return "idle", f"You are already in {label}."
    return "no", "We couldn't add you right now. Please try again."


pending_join = st.session_state.pop("pending_join", None)
if pending_join:
    st.session_state["join_msg"] = try_join(pending_join)

# ============================================================
# HELPERS
# ============================================================


def attendance_note(present, total):
    """(css_class, text) telling the student where they stand against the limit."""
    if total == 0:
        return "idle", "No classes recorded yet"
    if present * 100 >= LOW_ATTENDANCE * total:
        can_miss = (100 * present - LOW_ATTENDANCE * total) // LOW_ATTENDANCE
        if can_miss >= 1:
            plural = "" if can_miss == 1 else "es"
            return "ok", f"✅ You can miss {can_miss} more class{plural} and stay above {LOW_ATTENDANCE}%"
        return "ok", f"⚠️ Missing the next class would drop you below {LOW_ATTENDANCE}%"
    need = -(-(LOW_ATTENDANCE * total - 100 * present) // (100 - LOW_ATTENDANCE))
    plural = "" if need == 1 else "es"
    return "no", f"⚠️ Attend the next {need} class{plural} in a row to get back to {LOW_ATTENDANCE}%"


def pct_bar(pct):
    colour = "#FF6960" if pct < LOW_ATTENDANCE else "#4D45DF"
    width = max(0, min(100, pct))
    return (
        f'<div class="pct"><div class="track"><div class="fill" style="width:{width:.1f}%;background:{colour}"></div></div>'
        f'<b style="color:{"#D63A31" if pct < LOW_ATTENDANCE else colour}">{pct:.0f}%</b></div>'
    )


def subject_cards_html(subjects, per_subject):
    cards = []
    for i, s in enumerate(subjects):
        bg, fg = TINTS[i % 3]
        present, total = per_subject.get(s["subject_id"], (0, 0))
        note_cls, note_text = attendance_note(present, total)
        teacher = s.get("teacher_name")
        teacher_html = f'<div class="sub-meta">👩‍🏫 {esc(teacher)}</div>' if teacher else ""
        if total:
            foot = (
                f'<div class="sub-meta" style="margin-bottom:8px">Attended {present} of {total} classes</div>'
                f"{pct_bar(present / total * 100)}"
            )
        else:
            foot = ""
        cards.append(
            f'<div class="sub" style="--accent:{ACCENTS[i % 3]}">'
            f'<div class="sub-top"><span class="sub-code" style="background:{bg};color:{fg}">{esc(s["subject_code"])}</span>'
            f'<span class="sub-sec">Section {esc(s.get("section"))}</span></div>'
            f'<div class="sub-name">{esc(s.get("subject_name") or "UNKNOWN")}</div>'
            f"{teacher_html}"
            f'<div class="sub-foot">{foot}<div class="note {note_cls}">{esc(note_text)}</div></div></div>'
        )
    return f'<div class="subs">{"".join(cards)}</div>'


def history_table_html(df):
    rows = []
    for r in df.itertuples(index=False):
        chip = (
            '<span class="chip ok">Present</span>'
            if r.is_present
            else '<span class="chip no">Absent</span>'
        )
        when = r.timestamp.strftime("%d %b %Y, %I:%M %p")
        rows.append(f"<tr><td>{when}</td><td>{esc(r.subject)}</td><td>{chip}</td></tr>")
    return (
        '<div class="tbl-wrap"><table class="tbl"><thead><tr>'
        "<th>When</th><th>Subject</th><th>Status</th>"
        f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


# ============================================================
# LOAD DATA
# ============================================================

try:
    student = student_db.get_student(student_id)
    subjects = student_db.get_enrolled_subjects(student_id)
    logs = student_db.get_student_logs(student_id)
except Exception as e:
    st.error(f"Could not load your dashboard: {e}")
    st.stop()

if not student:
    st.error("Your account could not be found. Please log in again.")
    if st.button("Back to Login", key="notfound_login"):
        for key in ("student_logged_in", "student_id", "student_name"):
            st.session_state.pop(key, None)
        st.switch_page(LOGIN_PAGE)
    st.stop()

subject_by_id = {s["subject_id"]: s for s in subjects}
subject_label = {
    sid: f"{s['subject_code']} - {s.get('subject_name') or 'UNKNOWN'} ({s.get('section')})"
    for sid, s in subject_by_id.items()
}

logs_df = pd.DataFrame(logs)
per_subject = {}
if not logs_df.empty:
    logs_df["timestamp"] = pd.to_datetime(logs_df["timestamp"], utc=True).dt.tz_convert(LOCAL_TZ)
    logs_df["is_present"] = logs_df["is_present"].fillna(False).astype(bool)
    logs_df["subject"] = logs_df["subject_id"].map(subject_label).fillna("Other subject")
    for sid, grp in logs_df.groupby("subject_id"):
        per_subject[sid] = (int(grp["is_present"].sum()), len(grp))

total_classes = len(logs_df)
attended = int(logs_df["is_present"].sum()) if total_classes else 0
overall = (attended / total_classes * 100) if total_classes else 0.0

# ============================================================
# TOP BAR
# ============================================================

bar_left, bar_right = st.columns([3, 1], vertical_alignment="center")
with bar_left:
    st.html(brand_html())
with bar_right:
    with st.container(key="corner_btn"):
        if st.button("Logout", key="logout"):
            for key in ("student_logged_in", "student_id", "student_name"):
                st.session_state.pop(key, None)
            st.session_state.student_auth_mode = "login"
            st.switch_page(LOGIN_PAGE)

# ============================================================
# HERO + STATS
# ============================================================

st.html(
    f'<div class="hero"><div class="hero-chip">{datetime.now().strftime("%A, %d %b %Y")}</div>'
    f'<div class="hero-title">Hi, {esc(student["name"])} 👋</div>'
    '<div class="hero-sub">Here is your attendance across all your subjects.</div></div>'
)

join_msg = st.session_state.pop("join_msg", None)
if join_msg:
    st.html(f'<div class="note {join_msg[0]}" style="margin:0 0 16px">{esc(join_msg[1])}</div>')

st.html(
    stats_html(
        [
            {"label": "Subjects", "value": len(subjects), "icon": "📚", "bg": "#EDEBFF"},
            {"label": "Classes recorded", "value": total_classes, "icon": "🗓️", "bg": "#FFE9E7"},
            {"label": "Classes attended", "value": attended, "icon": "✅", "bg": "#FFF3CC"},
            {"label": "Overall attendance", "value": f"{overall:.1f}%", "ring": overall},
        ]
    )
)

# ============================================================
# TABS
# ============================================================

tab_subjects, tab_history = st.tabs(["📚 My Subjects", "🗓️ History"])

with tab_subjects:
    with st.container(key="card_join"):
        heading("Join a class", "Scan your teacher's QR code with your phone camera, or type the join code here.")
        j_left, j_right = st.columns([3, 1], vertical_alignment="bottom")
        with j_left:
            typed_code = st.text_input("Join code", placeholder="e.g. ABCD-2345", key="join_code_input")
        with j_right:
            if st.button("Join", key="join_btn"):
                st.session_state["join_msg"] = try_join(typed_code)
                st.rerun()

    st.write("")
    if not subjects:
        with st.container(key="card_no_subjects"):
            empty_state(
                "📚",
                "You are not enrolled in any subject yet",
                "Scan your teacher's QR code or enter a join code above, and your subjects will appear here.",
            )
    else:
        low = [
            subject_label[sid]
            for sid, (p, t) in per_subject.items()
            if sid in subject_label and t and p * 100 < LOW_ATTENDANCE * t
        ]
        if low:
            st.warning(f"Below {LOW_ATTENDANCE}% in: " + ", ".join(low))
        st.html(subject_cards_html(subjects, per_subject))

with tab_history:
    with st.container(key="card_history"):
        if logs_df.empty:
            empty_state("🗓️", "No attendance yet", "Your classes will be listed here once attendance is taken.")
        else:
            table = logs_df[["timestamp", "subject", "is_present"]].sort_values("timestamp", ascending=False)
            heading("Attendance history", f"Latest {min(len(table), MAX_HISTORY_ROWS)} of {len(table)}")
            st.html(history_table_html(table.head(MAX_HISTORY_ROWS)))

footer()
