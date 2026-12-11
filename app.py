import streamlit as st
import base64
import os

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Smart Attendance",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STUDENT_IMAGE = os.path.join(BASE_DIR, "assets", "student.png")

TEACHER_IMAGE = os.path.join(BASE_DIR, "assets", "teacher.png")


# ============================================================
# IMAGE LOADER
# ============================================================


def load_image(path):

    if not os.path.exists(path):
        return None

    with open(path, "rb") as file:
        return base64.b64encode(file.read()).decode("utf-8")


student_img = load_image(STUDENT_IMAGE)
teacher_img = load_image(TEACHER_IMAGE)


# ============================================================
# CHECK IMAGES
# ============================================================

if student_img is None:

    st.error(
        "Student image not found.\n\n"
        "Please make sure this file exists:\n"
        "assets/student.png"
    )

    st.stop()


if teacher_img is None:

    st.error(
        "Teacher image not found.\n\n"
        "Please make sure this file exists:\n"
        "assets/teacher.png"
    )

    st.stop()


# ============================================================
# PORTAL NAVIGATION
# ============================================================

portal = st.query_params.get("portal")


if portal == "student":

    st.switch_page("pages/student.py")


if portal == "teacher":

    st.switch_page("pages/teacher.py")


# ============================================================
# GLOBAL CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ========================================================
       FIX INPUT TEXT COLOR (was inheriting white from dark theme,
       making typed text invisible on light input backgrounds)
    ======================================================== */

    input, textarea {
        color: #24243A !important;
        caret-color: #24243A !important;
    }

    /* Keep input backgrounds solid white no matter what — Chrome
       overrides the background (often to black/dark) on its own
       autofill / "suggested strong password" state; this forces it
       back with a huge inset box-shadow trick (the standard fix). */
    input:-webkit-autofill,
    input:-webkit-autofill:hover,
    input:-webkit-autofill:focus,
    input:-webkit-autofill:active {
        -webkit-text-fill-color: #24243A !important;
        -webkit-box-shadow: 0 0 0px 1000px #FFFFFF inset !important;
        box-shadow: 0 0 0px 1000px #FFFFFF inset !important;
        transition: background-color 9999s ease-in-out 0s;
    }

    /* Hide Chrome's own built-in password-manager icon inside
       <input type="password"> fields — we already provide our own
       eye-toggle button, so this stops the duplicate icon. */
    input[type="password"]::-webkit-credentials-auto-fill-button,
    input[type="password"]::-webkit-strong-password-auto-fill-button,
    input[type="password"]::-webkit-caps-lock-indicator {
        display: none !important;
        visibility: hidden !important;
        pointer-events: none !important;
        position: absolute !important;
        right: 0 !important;
    }
    input[type="password"]::-ms-reveal,
    input[type="password"]::-ms-clear {
        display: none !important;
    }

    /* Streamlit's own text-input wrapper turns its border red and
       shows "Press Enter to apply" while a typed value hasn't been
       submitted yet — normal Streamlit behavior, but the red clashed
       with the theme and read as "the box changed color". Pin the
       border to fixed theme colors so it never visibly changes,
       whether the value is committed or not. */
    div[data-testid="stTextInputRootElement"],
    .stApp div[data-testid="stTextInputRootElement"] {
        border-color: #E4E2F6 !important;
        background: #FFFFFF !important;
        box-shadow: none !important;
    }
    div[data-testid="stTextInputRootElement"]:focus-within,
    .stApp div[data-testid="stTextInputRootElement"]:focus-within {
        border-color: #4D45DF !important;
    }
    div[data-testid="InputInstructions"] span {
        color: #9B98B5 !important;
    }

    /* ========================================================
       REMOVE STREAMLIT DEFAULT UI
    ======================================================== */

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

    [data-testid="stDecoration"] {
        display: none !important;
    }


    /* ========================================================
       MAIN STREAMLIT CONTAINER
    ======================================================== */

    .block-container {

        max-width: 1200px !important;

        padding-top: 0 !important;
        padding-bottom: 0 !important;

        padding-left: 8% !important;
        padding-right: 8% !important;

        margin: 0 auto !important;

    }


    /* ========================================================
       APPLICATION BACKGROUND
    ======================================================== */

    .stApp {

        min-height: 100vh;

        background:
            linear-gradient(
                135deg,
                #7772F2 0%,
                #625BEF 48%,
                #4B46DF 100%
            );

        overflow-x: hidden;

    }


    /* ========================================================
       BACKGROUND CIRCLE - TOP LEFT
    ======================================================== */

    .bg-left {

        position: fixed;

        width: 270px;
        height: 270px;

        top: -105px;
        left: -60px;

        border-radius: 50%;

        background:
            rgba(255, 255, 255, 0.10);

        pointer-events: none;

        z-index: 0;

    }


    /* ========================================================
       BACKGROUND CIRCLE - BOTTOM RIGHT
    ======================================================== */

    .bg-right {

        position: fixed;

        width: 245px;
        height: 245px;

        right: -65px;
        bottom: 20px;

        border-radius: 50%;

        background:
            rgba(255, 255, 255, 0.09);

        pointer-events: none;

        z-index: 0;

    }


    /* ========================================================
       MAIN DASHBOARD
    ======================================================== */

    .dashboard {

        width: 100%;

        min-height: 100vh;

        box-sizing: border-box;

        position: relative;

        z-index: 2;

        display: flex;

        flex-direction: column;

        align-items: center;

    }


    /* ========================================================
       HEADER
    ======================================================== */

    .header {

        width: 100%;

        display: flex;

        flex-direction: column;

        align-items: center;

        text-align: center;

        padding-top: 32px;

    }


    /* ========================================================
       LOGO
    ======================================================== */

    .logo {

        width: 88px;
        height: 88px;

        border-radius: 25px;

        background: #FFCA3D;

        display: flex;

        align-items: center;

        justify-content: center;

        box-shadow:
            0 12px 30px rgba(0, 0, 0, 0.16);

        transition:
            transform 0.25s ease,
            box-shadow 0.25s ease;

    }


    .logo:hover {

        transform:
            translateY(-3px);

        box-shadow:
            0 17px 35px rgba(0, 0, 0, 0.20);

    }


    .logo-icon {

        font-size: 43px;

        line-height: 1;

    }


    /* ========================================================
       MAIN TITLE
    ======================================================== */

    .title {

        margin-top: 17px;

        padding: 0;

        color: #FFFFFF;

        font-family:
            Arial,
            Helvetica,
            sans-serif;

        font-size: 55px;

        font-weight: 900;

        line-height: 0.94;

        letter-spacing: -2.5px;

        text-align: center;

        text-shadow:
            0 5px 18px rgba(0, 0, 0, 0.08);

    }


    /* ========================================================
       SUBTITLE
    ======================================================== */

    .subtitle {

        margin-top: 13px;

        color:
            rgba(255, 255, 255, 0.90);

        font-family:
            Arial,
            Helvetica,
            sans-serif;

        font-size: 17px;

        font-weight: 500;

        line-height: 1;

    }


    /* ========================================================
       PORTAL AREA

       310px + 24px + 310px = 644px
    ======================================================== */

    .portal-area {

        width: 644px;

        margin-top: 24px;

        display: flex;

        flex-direction: row;

        justify-content: center;

        align-items: flex-start;

        gap: 24px;

    }


    /* ========================================================
       INDIVIDUAL PORTAL

       CARD + BUTTON ARE INSIDE THE SAME CONTAINER
    ======================================================== */

    .portal {

        width: 310px;

        min-width: 310px;

        max-width: 310px;

        display: flex;

        flex-direction: column;

        align-items: stretch;

    }


    /* ========================================================
       CARD
    ======================================================== */

    .portal-card {

        width: 310px;

        height: 360px;

        box-sizing: border-box;

        background:
            rgba(250, 249, 255, 0.98);

        border-radius: 27px;

        padding:
            26px 27px 10px 27px;

        display: flex;

        flex-direction: column;

        box-shadow:
            0 18px 40px
            rgba(32, 29, 115, 0.22);

        transition:
            transform 0.28s ease,
            box-shadow 0.28s ease;

    }


    /* ========================================================
       CARD HOVER ANIMATION
    ======================================================== */

    .portal-card:hover {

        transform:
            translateY(-8px);

        box-shadow:
            0 28px 55px
            rgba(32, 29, 115, 0.30);

    }


    /* ========================================================
       CARD TITLE
    ======================================================== */

    .card-title {

        color: #29273F;

        font-family:
            Arial,
            Helvetica,
            sans-serif;

        font-size: 23px;

        font-weight: 800;

        line-height: 1;

    }


    /* ========================================================
       CARD ROLE
    ======================================================== */

    .card-role {

        margin-top: 6px;

        color: #68667E;

        font-family:
            Arial,
            Helvetica,
            sans-serif;

        font-size: 16px;

        font-weight: 600;

        line-height: 1;

    }


    /* ========================================================
       IMAGE AREA
    ======================================================== */

    .image-area {

        flex: 1;

        display: flex;

        align-items: center;

        justify-content: center;

        overflow: hidden;

    }


    /* ========================================================
       CHARACTER IMAGE
    ======================================================== */

    .character {

        width: 230px;

        height: 230px;

        object-fit: contain;

        display: block;

        transition:
            transform 0.28s ease;

    }


    /* ========================================================
       CHARACTER HOVER ANIMATION
    ======================================================== */

    .portal-card:hover .character {

        transform:
            scale(1.04);

    }


    /* ========================================================
       PORTAL BUTTON
    ======================================================== */

    .portal-button {

        width: 310px;

        height: 50px;

        margin-top: 9px;

        flex-shrink: 0;

        box-sizing: border-box;

        display: flex;

        align-items: center;

        justify-content: center;

        text-decoration: none;

        border-radius: 14px;

        color: #FFFFFF;

        font-family:
            Arial,
            Helvetica,
            sans-serif;

        font-size: 16px;

        font-weight: 800;

        line-height: 1;

        transition:
            transform 0.22s ease,
            box-shadow 0.22s ease,
            background 0.22s ease;

    }


    /* ========================================================
       STUDENT BUTTON
    ======================================================== */

    .student-button {

        background: #4D45DF;

    }


    .student-button:hover {

        background: #4038CE;

        transform:
            translateY(-3px);

        box-shadow:
            0 10px 22px
            rgba(77, 69, 223, 0.32);

    }


    /* ========================================================
       TEACHER BUTTON
    ======================================================== */

    .teacher-button {

        background: #FF6960;

    }


    .teacher-button:hover {

        background: #ED5951;

        transform:
            translateY(-3px);

        box-shadow:
            0 10px 22px
            rgba(255, 105, 96, 0.32);

    }


    /* ========================================================
       FOOTER
    ======================================================== */

    .footer {

        margin-top: 24px;

        margin-bottom: 20px;

        color:
            rgba(255, 255, 255, 0.68);

        font-family:
            Arial,
            Helvetica,
            sans-serif;

        font-size: 14px;

        font-weight: 500;

        text-align: center;

    }


    .heart {

        color: #FFAAA5;

    }


    /* ========================================================
       TABLET
    ======================================================== */

    @media (max-width: 800px) {

        .block-container {

            padding-left: 5% !important;
            padding-right: 5% !important;

        }

        .portal-area {

            width: 644px;

        }

    }


    /* ========================================================
       MOBILE
    ======================================================== */

    @media (max-width: 700px) {

        .header {

            padding-top: 28px;

        }


        .logo {

            width: 76px;
            height: 76px;

            border-radius: 22px;

        }


        .logo-icon {

            font-size: 37px;

        }


        .title {

            font-size: 42px;

            letter-spacing: -1.5px;

        }


        .subtitle {

            font-size: 15px;

        }


        .portal-area {

            width: 310px;

            flex-direction: column;

            align-items: center;

            gap: 22px;

        }

    }


    /* ========================================================
       SMALL MOBILE
    ======================================================== */

    @media (max-width: 400px) {

        .title {

            font-size: 36px;

        }


        .portal-area {

            width: 290px;

        }


        .portal {

            width: 290px;

            min-width: 290px;

            max-width: 290px;

        }


        .portal-card {

            width: 290px;

            height: 350px;

        }


        .portal-button {

            width: 290px;

        }


        .character {

            width: 215px;

            height: 215px;

        }

    }


    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DASHBOARD HTML
# ============================================================

st.html(f"""
    <div class="dashboard">

        <!-- ==================================================
             BACKGROUND DECORATIONS
        ================================================== -->

        <div class="bg-left"></div>

        <div class="bg-right"></div>


        <!-- ==================================================
             HEADER
        ================================================== -->

        <div class="header">

            <div class="logo">

                <div class="logo-icon">
                    🎓
                </div>

            </div>


            <div class="title">

                SMART<br>
                ATTENDANCE

            </div>


            <div class="subtitle">

                Choose your portal to continue

            </div>

        </div>


        <!-- ==================================================
             PORTAL SECTION
        ================================================== -->

        <div class="portal-area">


            <!-- ==============================================
                 STUDENT PORTAL
            =============================================== -->

            <div class="portal">


                <!-- CARD -->

                <div class="portal-card">

                    <div class="card-title">

                        I'm a

                    </div>


                    <div class="card-role">

                        Student

                    </div>


                    <div class="image-area">

                        <img
                            class="character"
                            src="data:image/png;base64,{student_img}"
                            alt="Student"
                        >

                    </div>

                </div>


                <!-- BUTTON -->

                <a
                    href="?portal=student"
                    class="portal-button student-button"
                >

                    Student Portal ↗

                </a>

            </div>


            <!-- ==============================================
                 TEACHER PORTAL
            =============================================== -->

            <div class="portal">


                <!-- CARD -->

                <div class="portal-card">

                    <div class="card-title">

                        I'm a

                    </div>


                    <div class="card-role">

                        Teacher

                    </div>


                    <div class="image-area">

                        <img
                            class="character"
                            src="data:image/png;base64,{teacher_img}"
                            alt="Teacher"
                        >

                    </div>

                </div>


                <!-- BUTTON -->

                <a
                    href="?portal=teacher"
                    class="portal-button teacher-button"
                >

                    Teacher Portal ↗

                </a>

            </div>


        </div>


        <!-- ==================================================
             FOOTER
        ================================================== -->

        <div class="footer">

            Smart Attendance
            <span class="heart">♥</span>
            for smarter classrooms

        </div>

    </div>
    """)
