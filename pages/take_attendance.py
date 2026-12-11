import uuid
from datetime import date

import streamlit as st

from database import attendance_db, face_service
from ui_theme import brand_html, empty_state, esc, footer, heading, inject_theme, stats_html

LOGIN_PAGE = "pages/teacher.py"
DASHBOARD_PAGE = "pages/teacher_dashboard.py"

PHOTO_ERRORS = {
    "no_face": "No faces were found in that photo. Use a clear, well-lit photo taken from the front of the class.",
    "bad_image": "That file couldn't be read as a photo. Please upload a JPG or PNG.",
}

# ============================================================
# PAGE CONFIG + THEME
# ============================================================

st.set_page_config(
    page_title="Take Attendance | Smart Attendance",
    page_icon="📷",
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_theme()

# ============================================================
# LOGIN GUARD
# ============================================================

if not st.session_state.get("teacher_logged_in"):
    st.html(brand_html())
    with st.container(key="card_guard"):
        empty_state("🔒", "Please log in", "Sign in with your teacher account to take attendance.")
        if st.button("Go to Teacher Login", key="guard_login"):
            st.session_state.teacher_auth_mode = "login"
            st.switch_page(LOGIN_PAGE)
    st.stop()

# ============================================================
# LOAD TEACHER + SUBJECTS
# ============================================================

try:
    teacher = attendance_db.get_teacher(st.session_state.get("teacher_username", ""))
    subjects = attendance_db.get_teacher_subjects(teacher["teacher_id"]) if teacher else []
except Exception as e:
    st.error(f"Could not load your account: {e}")
    st.stop()

if not teacher:
    st.error("Teacher account not found. Please log in again.")
    st.stop()

# ============================================================
# TOP BAR + HERO
# ============================================================

bar_left, bar_right = st.columns([3, 1], vertical_alignment="center")
with bar_left:
    st.html(brand_html())
with bar_right:
    with st.container(key="corner_btn"):
        if st.button("← Dashboard", key="back_dash"):
            st.switch_page(DASHBOARD_PAGE)

st.html(
    '<div class="hero"><div class="hero-chip">📷 Take attendance</div>'
    '<div class="hero-title">Who is in class today?</div>'
    '<div class="hero-sub">Scan a group photo of the class, or mark attendance by hand.</div></div>'
)

saved = st.session_state.pop("att_saved", None)
if saved:
    with st.container(key="card_saved"):
        st.html(
            f'<div class="sec-title">✅ {esc(saved)}</div>'
            '<div class="sec-sub">You can see it on your dashboard under Records.</div>'
        )

if not subjects:
    with st.container(key="card_nosubjects"):
        empty_state("📚", "No subjects yet", "Add a subject and enroll students from your dashboard first.")
        if st.button("Go to Dashboard", key="to_dash"):
            st.switch_page(DASHBOARD_PAGE)
    st.stop()

# ============================================================
# CLASS + DATE
# ============================================================

subject_label = {
    s["subject_id"]: f"{s['subject_code']} · {s.get('subject_name') or 'UNKNOWN'} — Section {s.get('section')}"
    for s in subjects
}

with st.container(key="card_setup"):
    heading("Which class?", "Pick the class and section, and the date of the lecture.")
    c1, c2 = st.columns([2, 1])
    with c1:
        subject_id = st.selectbox(
            "Class & section",
            options=list(subject_label.keys()),
            format_func=lambda x: subject_label[x],
            key="att_subject",
        )
    with c2:
        day = st.date_input("Date", value=date.today(), max_value=date.today(), format="DD/MM/YYYY", key="att_day")

try:
    roster = attendance_db.get_roster(subject_id)
    existing = attendance_db.get_day_logs(subject_id, day)
except Exception as e:
    st.error(f"Could not load this class: {e}")
    st.stop()

if not roster:
    with st.container(key="card_noroster"):
        empty_state(
            "🧑‍🎓",
            "No students enrolled in this class",
            "Enroll students from the My Subjects tab on your dashboard, then come back.",
        )
    st.stop()

with_face = sum(1 for s in roster if s.get("face_embedding"))
without_face = len(roster) - with_face
existing_ids = [r["id"] for r in existing]
existing_present = {r["student_id"]: bool(r["is_present"]) for r in existing}

with st.container(key="card_info"):
    st.html(
        f'<div class="steps"><div class="step"><b>👥</b>{len(roster)} students enrolled</div>'
        f'<div class="step"><b>🙂</b>{with_face} with a registered face</div>'
        f'<div class="step"><b>{"⚠️" if without_face else "✅"}</b>{without_face} without a registered face</div></div>'
    )
    if without_face:
        st.html(
            '<div class="note idle">Students without a registered face cannot be recognised from a photo. '
            "They default to absent, so tick them yourself if they are in class.</div>"
        )
    replace_ok = True
    if existing:
        n_p = sum(existing_present.values())
        st.html(
            f'<div class="note no">⚠️ Attendance for this class on {day.strftime("%d %b %Y")} is already saved '
            f"({n_p} present, {len(existing) - n_p} absent). Saving again will replace it.</div>"
        )
        replace_ok = st.checkbox("Replace the saved attendance for this date", key=f"replace_{subject_id}_{day}")

# ============================================================
# HELPERS
# ============================================================


def checklist(prefix, notes=None):
    """One checkbox per enrolled student. State lives in st.session_state[f'{prefix}_{id}']."""
    values = {}
    cols = st.columns(3)
    for i, s in enumerate(roster):
        sid = s["student_id"]
        label = s["name"] + (notes.get(sid, "") if notes else "")
        with cols[i % 3]:
            values[sid] = st.checkbox(label, key=f"{prefix}_{sid}")
    return values


def preset(prefix, defaults):
    """Give every checkbox its starting value (only the first time it appears)."""
    for s in roster:
        st.session_state.setdefault(f"{prefix}_{s['student_id']}", bool(defaults.get(s["student_id"], False)))


def set_all(prefix, value):
    for s in roster:
        st.session_state[f"{prefix}_{s['student_id']}"] = value


def save(values, clear_photo=False):
    ok, message = attendance_db.save_attendance(
        subject_id, day, values, replace_ids=existing_ids if existing else None
    )
    if not ok:
        st.error(f"Could not save attendance: {message}")
        return
    if clear_photo:
        st.session_state.pop("photo_run", None)
    st.session_state["att_saved"] = f"{message} ({subject_label[subject_id]}, {day.strftime('%d %b %Y')})"
    st.rerun()


# ============================================================
# TABS
# ============================================================

tab_photo, tab_manual = st.tabs(["📷 Group photo", "✍️ Manual"])

# ---------------- GROUP PHOTO ----------------

with tab_photo:
    with st.container(key="card_photo"):
        heading(
            "Scan a class photo",
            "Upload one photo of the whole class. Every face is matched to the students enrolled in this class.",
        )
        photo = st.file_uploader("Class group photo", type=["jpg", "jpeg", "png"], key=f"upl_{subject_id}")
        with st.expander("Advanced settings"):
            tolerance = st.slider(
                "Match strictness",
                0.35,
                0.65,
                face_service.FACE_TOLERANCE,
                0.01,
                help="Lower is stricter: fewer wrong matches but more students missed. Higher is more lenient.",
            )
            deep = st.checkbox("Look harder for small faces (slower)", key="deep_scan")
        st.html(
            '<div class="privacy">🔒 The photo is processed in memory and is not stored. '
            "Tips: photograph from the front, with good light and every face visible.</div>"
        )
        scan = st.button("🔍 Scan photo", key="scan_btn", disabled=photo is None)

    if scan and photo is not None:
        with st.spinner("Finding and matching faces… large photos can take up to a minute."):
            try:
                result, error = face_service.analyze_group_photo(
                    photo.getvalue(), roster, tolerance=tolerance, upsample=2 if deep else 1
                )
            except RuntimeError as e:
                result, error = None, None
                st.error(str(e))
        if error:
            st.error(PHOTO_ERRORS.get(error, "Something went wrong reading the photo."))
        elif result:
            result.update(run_id=uuid.uuid4().hex[:8], subject_id=subject_id, day=day)
            st.session_state["photo_run"] = result

    run = st.session_state.get("photo_run")
    if run and run["subject_id"] == subject_id and run["day"] == day:
        matched_ids = set(run["matches"])
        st.html(
            stats_html(
                [
                    {"label": "Faces in photo", "value": run["n_faces"], "icon": "🙂", "bg": "#EDEBFF"},
                    {"label": "Recognised (present)", "value": len(matched_ids), "icon": "✅", "bg": "#E3F6EA"},
                    {"label": "Not found (absent)", "value": len(roster) - len(matched_ids), "icon": "❌", "bg": "#FFE9E7"},
                    {"label": "Unrecognised faces", "value": run["unknown_faces"], "icon": "❓", "bg": "#FFF3CC"},
                ]
            )
        )
        with st.container(key="card_scanned"):
            heading("What the scan found", "Green boxes were matched to a student. Coral boxes matched nobody in this class.")
            st.image(run["annotated_jpeg"])
            if run["unknown_faces"]:
                st.html(
                    f'<div class="note idle">{run["unknown_faces"]} face(s) did not match anyone in this class. '
                    "They may be visitors, students from another section, or students whose face is not registered.</div>"
                )

        prefix = f"ph_{run['run_id']}"
        preset(prefix, {sid: True for sid in matched_ids})
        borderline = face_service.BORDERLINE_MARGIN
        notes = {}
        for sid, dist in run["matches"].items():
            if dist >= run["tolerance"] - borderline:
                notes[sid] = "  ⚠️ check"
        for sid in run["no_face_on_file"]:
            notes[sid] = "  (no face registered)"

        with st.container(key="card_review"):
            heading(
                "Review before saving",
                "Everyone recognised is ticked as present. Fix any mistakes, then save. ⚠️ marks matches the system is less sure about.",
            )
            b1, b2, _ = st.columns([1, 1, 3])
            b1.button("Tick all", key="ph_all", on_click=set_all, args=(prefix, True))
            b2.button("Untick all", key="ph_none", on_click=set_all, args=(prefix, False))
            values = checklist(prefix, notes)
            n_present = sum(values.values())
            if st.button(
                f"Save attendance — {n_present} present, {len(values) - n_present} absent",
                key="save_photo",
                disabled=not replace_ok,
            ):
                save(values, clear_photo=True)

# ---------------- MANUAL ----------------

with tab_manual:
    with st.container(key="card_manual"):
        heading(
            "Mark attendance by hand",
            "Tick the students who are present. Anyone left unticked is marked absent."
            + (" Pre-filled from the attendance already saved for this date." if existing else ""),
        )
        prefix = f"man_{subject_id}_{day.isoformat()}"
        preset(prefix, existing_present)
        b1, b2, _ = st.columns([1, 1, 3])
        b1.button("Mark all present", key="man_all", on_click=set_all, args=(prefix, True))
        b2.button("Mark all absent", key="man_none", on_click=set_all, args=(prefix, False))
        values = checklist(prefix)
        n_present = sum(values.values())
        if st.button(
            f"Save attendance — {n_present} present, {len(values) - n_present} absent",
            key="save_manual",
            disabled=not replace_ok,
        ):
            save(values)

footer()
