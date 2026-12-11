import streamlit as st

from database import face_service, join_service, student_db
from ui_theme import brand_html, esc, footer, inject_theme

HOME_PAGE = "app.py"
DASHBOARD_PAGE = "pages/student_dashboard.py"

# ============================================================
# PAGE CONFIG + THEME
# ============================================================

st.set_page_config(
    page_title="Student Portal | Smart Attendance",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_theme()

# ============================================================
# SESSION STATE
# ============================================================

st.session_state.setdefault("student_auth_mode", "login")
st.session_state.setdefault("student_logged_in", False)

# Opened from a teacher's QR code (…/student?join=CODE): remember the code so the
# student is added to that subject right after logging in.
scanned = st.query_params.get("join")
if scanned:
    st.session_state["pending_join"] = join_service.normalize_code(scanned)

# Already signed in? Go straight to the dashboard.
if st.session_state.student_logged_in and st.session_state.get("student_id") is not None:
    st.switch_page(DASHBOARD_PAGE)

mode = st.session_state.student_auth_mode

FACE_ERRORS = {
    "no_face": "We couldn't see a face in that photo. Move closer, face the light and retake it.",
    "multiple_faces": "More than one face is in the photo. Make sure only you are in the frame.",
    "bad_image": "We couldn't read that photo. Please retake it.",
}

# ============================================================
# TOP BAR
# ============================================================

bar_left, bar_right = st.columns([3, 1], vertical_alignment="center")
with bar_left:
    st.html(brand_html())
with bar_right:
    with st.container(key="corner_btn"):
        if st.button("← Back to Home", key="home_btn"):
            st.switch_page(HOME_PAGE)

# ============================================================
# TITLE
# ============================================================

if mode == "login":
    title, subtitle = "Login with Face ID", "Look at the camera and take a photo to sign in."
else:
    title, subtitle = "Register Your Face", "Create your student profile so the camera can recognise you."

st.html(
    f'<div class="auth-wrap"><div class="auth-title">{esc(title)}</div>'
    f'<div class="auth-subtitle">{esc(subtitle)}</div></div>'
)

flash = st.session_state.pop("flash", None)
if flash:
    st.toast(flash, icon="✅")

# Tell the student which class the scanned QR is for.
pending_code = st.session_state.get("pending_join")
pending_subject = None
if pending_code:
    cache = st.session_state.setdefault("pending_subject_cache", {})
    if pending_code not in cache:
        cache[pending_code] = student_db.get_subject_by_code(pending_code)
    pending_subject = cache[pending_code]
    if pending_subject:
        st.html(
            '<div class="auth-wrap"><div class="note ok" style="margin-top:0">'
            f'📲 You are joining <b>{esc(pending_subject["subject_code"])} · {esc(pending_subject.get("subject_name") or "UNKNOWN")}</b> '
            f'(Section {esc(pending_subject.get("section"))}). Log in with Face ID to continue.</div></div>'
        )
    else:
        st.session_state.pop("pending_join", None)
        st.html(
            '<div class="auth-wrap"><div class="note no" style="margin-top:0">'
            "This join link is not valid any more. Ask your teacher for a fresh QR code.</div></div>"
        )

# ============================================================
# HELPERS
# ============================================================


def read_face(photo):
    """Photo -> embedding, or None after showing the reason."""
    try:
        embedding, error = face_service.get_embedding(photo.getvalue())
    except RuntimeError as e:
        st.error(str(e))
        return None
    if error:
        st.error(FACE_ERRORS.get(error, "We couldn't read that photo. Please retake it."))
        return None
    return embedding


def load_known_faces():
    try:
        return student_db.get_students_with_faces()
    except Exception as e:
        st.error(f"Could not reach the database: {e}")
        return None


# ============================================================
# CARD
# ============================================================

with st.container(key="card_auth"):
    if mode == "login":
        st.html(
            '<div class="steps">'
            '<div class="step"><b>1</b>Face the camera</div>'
            '<div class="step"><b>2</b>Take a photo</div>'
            '<div class="step"><b>3</b>You are signed in</div></div>'
        )

        photo = st.camera_input("Position your face in the center", key="cam_login")

        matched = None
        if photo is not None:
            with st.spinner("Checking your face…"):
                embedding = read_face(photo)
                if embedding is not None:
                    known = load_known_faces()
                    if known is not None:
                        if not known:
                            st.error("No faces are registered yet. Use the link below to register first.")
                        else:
                            matched, _ = face_service.find_match(embedding, known)
                            if matched is None:
                                st.error(
                                    "We couldn't recognise you. Retake the photo, "
                                    "or register your face if you are new."
                                )

        if matched is not None:
            st.session_state.student_logged_in = True
            st.session_state.student_id = matched["student_id"]
            st.session_state.student_name = matched["name"]
            st.switch_page(DASHBOARD_PAGE)

        st.html('<div class="privacy">🔒 Your photo is only used to find your match and is not stored.</div>')

    else:
        st.html(
            '<div class="steps">'
            '<div class="step"><b>1</b>Enter your name</div>'
            '<div class="step"><b>2</b>Take a clear photo</div>'
            '<div class="step"><b>3</b>Register</div></div>'
        )

        name = st.text_input("Full name", placeholder="Enter your full name", key="reg_name")
        photo = st.camera_input("Position your face in the center", key="cam_register")

        if st.button("Register my face", key="reg_btn"):
            clean_name = name.strip()
            if not clean_name:
                st.error("Please enter your full name.")
            elif photo is None:
                st.error("Please take a photo first.")
            else:
                with st.spinner("Registering…"):
                    embedding = read_face(photo)
                    outcome = None
                    if embedding is not None:
                        known = load_known_faces()
                        if known is not None:
                            duplicate, _ = face_service.find_match(embedding, known)
                            if duplicate is not None:
                                st.error("This face is already registered. Please log in instead.")
                            else:
                                outcome = student_db.create_student(clean_name, embedding)

                if outcome is not None:
                    ok, detail = outcome
                    if ok:
                        st.session_state.student_auth_mode = "login"
                        st.session_state["flash"] = (
                            "You are registered! Log in with Face ID to join your class."
                            if st.session_state.get("pending_join")
                            else "You are registered! Scan your teacher's QR code or ask them to enroll you, then log in."
                        )
                        st.rerun()
                    else:
                        st.error(f"Registration failed: {detail}")

        st.html(
            '<div class="privacy">🔒 We store a numeric face signature, not your photo. '
            "After registering, scan your teacher's QR code to join a subject.</div>"
        )

    st.write("")
    with st.container(key="switch_mode"):
        if mode == "login":
            if st.button("New here? Register your face", key="to_register"):
                st.session_state.student_auth_mode = "register"
                st.rerun()
        else:
            if st.button("Already registered? Log in with Face ID", key="to_login"):
                st.session_state.student_auth_mode = "login"
                st.rerun()

footer()
