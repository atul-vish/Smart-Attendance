import streamlit as st
import hashlib
import json
import os
import re
import time

from database.db import check_teacher_exists, create_teacher, teacher_login

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Teacher Portal | Smart Attendance",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")

TEACHERS_FILE = os.path.join(DATA_DIR, "teachers.json")


# ============================================================
# CREATE DATA FOLDER
# ============================================================

os.makedirs(DATA_DIR, exist_ok=True)


# ============================================================
# CREATE TEACHER FILE
# ============================================================

if not os.path.exists(TEACHERS_FILE):

    with open(TEACHERS_FILE, "w", encoding="utf-8") as f:

        json.dump({}, f, indent=4)


# ============================================================
# SESSION STATE
# ============================================================

if "teacher_auth_mode" not in st.session_state:
    st.session_state.teacher_auth_mode = "register"


if "teacher_logged_in" not in st.session_state:
    st.session_state.teacher_logged_in = False


# ============================================================
# FUNCTIONS
# ============================================================


def load_teachers():

    try:

        with open(TEACHERS_FILE, "r", encoding="utf-8") as f:

            return json.load(f)

    except Exception:

        return {}


def save_teachers(teachers):

    with open(TEACHERS_FILE, "w", encoding="utf-8") as f:

        json.dump(teachers, f, indent=4)


def hash_password(password):

    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def valid_username(username):

    return bool(re.match(r"^[a-zA-Z0-9_]{3,30}$", username))


# ============================================================
# GLOBAL CSS
#
# IMPORTANT: every line below is flush-left (no leading spaces).
# Streamlit passes this string to a Markdown renderer before it
# looks for raw HTML — and Markdown treats any line indented by
# 4+ spaces (after a blank line) as a literal code block instead
# of parsing it. Keeping this flush-left is what makes it apply
# as real CSS instead of being printed as text on the page.
# ============================================================

st.markdown(
    """
<style>
#MainMenu {
display: none !important;
}
header {
display: none !important;
}
footer {
display: none !important;
}
[data-testid="stHeader"] {
display: none !important;
}
[data-testid="stToolbar"] {
display: none !important;
}
.stApp {
min-height: 100vh;
background: linear-gradient(135deg, #7772F2 0%, #625BEF 48%, #4B46DF 100%);
overflow-x: hidden;
}
.block-container {
max-width: 1200px !important;
padding-top: 0 !important;
padding-bottom: 20px !important;
padding-left: 8% !important;
padding-right: 8% !important;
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
.top-bar {
width: 100%;
display: flex;
align-items: center;
justify-content: space-between;
padding-top: 28px;
position: relative;
z-index: 5;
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
color: white;
font-family: Arial, Helvetica, sans-serif;
font-size: 27px;
line-height: 0.82;
font-weight: 900;
letter-spacing: -1px;
}
.brand-text span {
display: block;
}
div.st-key-teacher_home_wrap {
position: absolute;
right: 8%;
top: 28px;
width: 160px;
z-index: 10;
}
div.st-key-teacher_home_wrap div.stButton > button {
width: 100% !important;
height: 46px !important;
border: none !important;
border-radius: 25px !important;
background: #FF6960 !important;
color: white !important;
font-family: Arial, Helvetica, sans-serif !important;
font-size: 14px !important;
font-weight: 800 !important;
transition: all 0.22s ease !important;
}
div.st-key-teacher_home_wrap div.stButton > button:hover {
background: #ED5951 !important;
transform: translateY(-2px) !important;
box-shadow: 0 9px 20px rgba(255,105,96,0.30) !important;
}
.auth-wrapper {
width: 100%;
max-width: 850px;
margin: 34px auto 0 auto;
position: relative;
z-index: 2;
}
.auth-title {
color: white;
font-family: Arial, Helvetica, sans-serif;
font-size: 42px;
font-weight: 900;
line-height: 1;
letter-spacing: -1.5px;
text-align: center;
}
.auth-subtitle {
color: rgba(255,255,255,0.85);
font-family: Arial, Helvetica, sans-serif;
font-size: 15px;
text-align: center;
margin-top: 10px;
}
div.st-key-form_card {
width: 100%;
max-width: 850px;
margin: 25px auto 0 auto;
padding: 30px 36px 28px 36px;
box-sizing: border-box;
border-radius: 27px;
background: rgba(249,248,255,0.98);
box-shadow: 0 20px 45px rgba(32,29,115,0.22);
}
.form-label {
color: #29273F;
font-family: Arial, Helvetica, sans-serif;
font-size: 14px;
font-weight: 700;
margin-bottom: 7px;
}
div[data-testid="stTextInput"] {
margin-bottom: 13px;
}
div[data-testid="stTextInput"] label {
display: none !important;
}
div[data-testid="stTextInput"] input {
width: 100% !important;
height: 48px !important;
box-sizing: border-box !important;
border: 1px solid rgba(80,78,105,0.22) !important;
border-radius: 12px !important;
background: white !important;
color: #29273F !important;
font-size: 15px !important;
padding: 0 16px !important;
transition: all 0.2s ease !important;
}
div[data-testid="stTextInput"] input:focus {
border: 1.5px solid #5D56EC !important;
box-shadow: 0 0 0 3px rgba(93,86,236,0.10) !important;
}
.form-divider {
width: 100%;
height: 1px;
background: rgba(80,78,105,0.13);
margin: 18px 0 20px 0;
}
div.stButton {
width: 100% !important;
}
div.stButton > button {
width: 100% !important;
height: 50px !important;
min-height: 50px !important;
border: none !important;
border-radius: 14px !important;
font-family: Arial, Helvetica, sans-serif !important;
font-size: 15px !important;
font-weight: 800 !important;
color: white !important;
transition: transform 0.22s ease, box-shadow 0.22s ease, background 0.22s ease !important;
}
div.st-key-register_btn div.stButton > button {
background: #4D45DF !important;
}
div.st-key-register_btn div.stButton > button:hover {
background: #4038CE !important;
transform: translateY(-2px) !important;
box-shadow: 0 9px 20px rgba(77,69,223,0.30) !important;
}
div.st-key-login_btn div.stButton > button {
background: #FF6960 !important;
}
div.st-key-login_btn div.stButton > button:hover {
background: #ED5951 !important;
transform: translateY(-2px) !important;
box-shadow: 0 9px 20px rgba(255,105,96,0.30) !important;
}
.auth-footer {
margin-top: 24px;
color: rgba(255,255,255,0.68);
font-family: Arial, Helvetica, sans-serif;
font-size: 14px;
text-align: center;
}
.heart {
color: #FFAAA5;
}
@media (max-width: 700px) {
.block-container {
padding-left: 5% !important;
padding-right: 5% !important;
}
.top-bar {
padding-top: 20px;
}
.brand-logo {
width: 54px;
height: 54px;
font-size: 27px;
}
.brand-text {
font-size: 21px;
}
div.st-key-teacher_home_wrap {
width: 125px;
}
.auth-wrapper {
margin-top: 28px;
}
.auth-title {
font-size: 34px;
}
div.st-key-form_card {
padding: 25px 22px;
}
}
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# BACKGROUND
# ============================================================

st.markdown(
    """
<div class="bg-left"></div><div class="bg-right"></div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# TOP BAR
# ============================================================

st.markdown(
    """
<div class="top-bar"><div class="brand"><div class="brand-logo">🎓</div><div class="brand-text"><span>SMART</span><span>ATTENDANCE</span></div></div></div>
""",
    unsafe_allow_html=True,
)


# Home button — a real container so the CSS above can position and
# style it reliably (a bare markdown div here would not actually
# contain the button, since each st.markdown call is independent).
with st.container(key="teacher_home_wrap"):
    if st.button("← Back to Home", key="teacher_home"):
        st.switch_page("app.py")


# ============================================================
# TITLE
# ============================================================

st.markdown(
    """
<div class="auth-wrapper"><div class="auth-title">Register Your Teacher Profile</div><div class="auth-subtitle">Create your teacher account to manage attendance</div></div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# FORM CARD
#
# A real container (not a markdown div spanning multiple calls) so
# every widget below is a genuine child of it, and the CSS keyed to
# "st-key-form_card" above can actually reach them.
# ============================================================

with st.container(key="form_card"):

    # ============================================================
    # REGISTER MODE
    # ============================================================

    if st.session_state.teacher_auth_mode == "register":

        # USERNAME

        st.markdown('<div class="form-label">Username</div>', unsafe_allow_html=True)

        username = st.text_input(
            "Username",
            placeholder="@yourusername",
            key="register_username",
            label_visibility="collapsed",
        )

        # FULL NAME

        st.markdown('<div class="form-label">Full Name</div>', unsafe_allow_html=True)

        full_name = st.text_input(
            "Full Name",
            placeholder="Enter your full name",
            key="register_full_name",
            label_visibility="collapsed",
        )

        # PASSWORD

        st.markdown('<div class="form-label">Password</div>', unsafe_allow_html=True)

        password = st.text_input(
            "Password",
            placeholder="Enter your password",
            type="password",
            key="register_password",
            label_visibility="collapsed",
        )

        # CONFIRM PASSWORD

        st.markdown(
            '<div class="form-label">Confirm Password</div>', unsafe_allow_html=True
        )

        confirm_password = st.text_input(
            "Confirm Password",
            placeholder="Confirm your password",
            type="password",
            key="register_confirm",
            label_visibility="collapsed",
        )

        # DIVIDER

        st.markdown('<div class="form-divider"></div>', unsafe_allow_html=True)

        # BUTTONS

        col1, col2 = st.columns(2, gap="medium")

        with col1:
            with st.container(key="register_btn"):
                register = st.button("Register Now ↗", key="register")

        with col2:
            with st.container(key="login_btn"):
                login_instead = st.button("Login Instead", key="login_instead")

        # SWITCH LOGIN

        if login_instead:

            st.session_state.teacher_auth_mode = "login"

            st.rerun()

        # REGISTER

        if register:

            username = username.strip().lower()

            full_name = full_name.strip()

            if not username:

                st.error("Please enter a username.")

            elif not valid_username(username):

                st.error(
                    "Username must contain only " "letters, numbers and underscores."
                )

            elif not full_name:

                st.error("Please enter your full name.")

            elif len(password) < 6:

                st.error("Password must contain at least 6 characters.")

            elif password != confirm_password:

                st.error("Please check the password")

            else:
                registration_successful, error_detail = create_teacher(
                    username, password, full_name
                )

                if registration_successful:
                    st.success("Success")
                    time.sleep(2)

                    st.session_state.teacher_auth_mode = "login"

                    st.rerun()
                else:
                    st.error(f"Registration failed: {error_detail}")

    # ============================================================
    # LOGIN MODE
    # ============================================================

    else:

        st.markdown(
            '<div style="text-align:center;color:#29273F;font-size:22px;font-weight:800;margin-bottom:20px;">Welcome Back, Teacher 👋</div>',
            unsafe_allow_html=True,
        )

        # USERNAME

        st.markdown('<div class="form-label">Username</div>', unsafe_allow_html=True)

        login_username = st.text_input(
            "Login Username",
            placeholder="@yourusername",
            key="login_username",
            label_visibility="collapsed",
        )

        # PASSWORD

        st.markdown('<div class="form-label">Password</div>', unsafe_allow_html=True)

        login_password = st.text_input(
            "Login Password",
            placeholder="Enter your password",
            type="password",
            key="login_password",
            label_visibility="collapsed",
        )

        st.markdown('<div class="form-divider"></div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2, gap="medium")

        with col1:
            with st.container(key="register_btn"):
                login = st.button("Login ↗", key="teacher_login")

        with col2:
            with st.container(key="login_btn"):
                register_instead = st.button("Register Instead", key="register_instead")

        # SWITCH REGISTER

        if register_instead:

            st.session_state.teacher_auth_mode = "register"

            st.rerun()

        # LOGIN

        if login:

            username = login_username.strip().lower()

            teacher, login_error = teacher_login(username, login_password)

            if teacher:

                st.session_state.teacher_logged_in = True

                st.session_state.teacher_username = username

                # st.toast() is a small, auto-dismissing bubble — combined
                # with switch_page() firing right after, it barely had time
                # to render before the page navigated away. A regular
                # inline banner (like the error messages already use)
                # stays fully visible for the whole pause below.
                st.success(
                    f"Welcome back, {teacher.get('name', 'Teacher')}! Redirecting to your dashboard…"
                )
                time.sleep(1.5)

                # IMPORTANT:
                # Change this to your real teacher dashboard
                # once teacher_dashboard.py is created.

                st.switch_page("pages/teacher_dashboard.py")

            elif login_error == "no_matching_username":

                st.error(
                    "Teacher account not found. If you just registered "
                    "with this exact username, this usually means "
                    "Row Level Security is blocking reads on the "
                    "'teacher' table in Supabase — check the dashboard."
                )

            elif login_error == "wrong_password":

                st.error("Incorrect password.")

            else:

                st.error(f"Login failed: {login_error}")


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
<div class="auth-footer">Smart Attendance <span class="heart">♥</span> for smarter classrooms</div>
""",
    unsafe_allow_html=True,
)
