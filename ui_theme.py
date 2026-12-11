"""Shared look & feel for the Smart Attendance student pages.

Same palette as the teacher pages: indigo gradient, yellow logo tile, coral
pills, soft white cards. Import inject_theme() once per page.
"""

import html
from datetime import datetime

import streamlit as st

LOW_ATTENDANCE = 75  # % under which attendance is flagged
LOCAL_TZ = datetime.now().astimezone().tzinfo

# (soft background, strong text) pairs + solid accents from the site palette
TINTS = [("#EDEBFF", "#4D45DF"), ("#FFE9E7", "#E5483F"), ("#FFF3CC", "#8A6400")]
ACCENTS = ["#4D45DF", "#FF6960", "#FFCA3D"]

# Kept flush-left on purpose: Streamlit runs this through Markdown first, and
# 4+ leading spaces would turn lines into a code block.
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
font-size: 27px;
line-height: 0.82;
font-weight: 900;
letter-spacing: -1px;
}
.brand-text span {
display: block;
}
div.st-key-corner_btn {
display: flex !important;
flex-direction: column !important;
align-items: flex-end !important;
}
div.st-key-corner_btn div.stButton {
width: auto !important;
}
div.st-key-corner_btn div.stButton > button, div.st-key-corner_btn div.stButton > button p {
white-space: nowrap !important;
}
div.st-key-corner_btn div.stButton > button {
height: 46px !important;
min-height: 46px !important;
padding: 0 28px !important;
border-radius: 25px !important;
background: #FF6960 !important;
}
div.st-key-corner_btn div.stButton > button:hover {
background: #ED5951 !important;
box-shadow: 0 9px 20px rgba(255,105,96,0.30) !important;
}
.auth-wrap {
text-align: center;
margin: 26px 0 24px 0;
}
.auth-title {
color: #FFFFFF;
font-size: 42px;
font-weight: 900;
line-height: 1;
letter-spacing: -1.5px;
text-shadow: 0 5px 18px rgba(0,0,0,0.10);
}
.auth-subtitle {
color: rgba(255,255,255,0.85);
font-size: 15px;
margin-top: 10px;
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
background: conic-gradient(var(--c, #4D45DF) calc(var(--p) * 1%), #E9E7FB 0);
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
div.st-key-card_auth {
max-width: 760px;
margin: 0 auto;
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
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, label[data-testid="stWidgetLabel"] p {
color: #29273F !important;
}
[data-testid="stWidgetLabel"] p {
font-size: 14px !important;
font-weight: 700 !important;
}
[data-testid="stCheckbox"] [data-testid="stMarkdownContainer"] p, [data-testid="stCheckbox"] label span {
color: #29273F !important;
font-size: 14.5px !important;
}
[data-testid="stFileUploaderDropzone"] {
background: #F1EFFF !important;
border: 2px dashed #4D45DF !important;
border-radius: 14px !important;
}
[data-testid="stFileUploaderDropzone"], [data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] small, [data-testid="stFileUploaderDropzone"] div {
color: #29273F !important;
}
[data-testid="stFileUploaderDropzone"] button {
background: #4D45DF !important;
color: #FFFFFF !important;
border: none !important;
}
[data-testid="stFileUploaderFile"], [data-testid="stFileUploaderFile"] * {
color: #29273F !important;
}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {
color: #29273F !important;
}
[data-testid="stExpander"] {
background: #FFFFFF !important;
border: 1px solid rgba(80,78,105,0.18) !important;
border-radius: 12px !important;
}
div[data-testid="stDateInput"] input, div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
background: #FFFFFF !important;
color: #29273F !important;
border-radius: 12px !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] * {
color: #29273F !important;
}
div.stElementContainer:has(> div.stButton) button:disabled {
opacity: 0.45 !important;
}
div[data-testid="stSlider"] * {
color: #29273F !important;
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
div[data-testid="stAlert"] {
border-radius: 14px !important;
}
div.stElementContainer:has(> div.stButton) {
width: 100% !important;
}
div.st-key-corner_btn div.stElementContainer:has(> div.stButton), div.st-key-switch_mode div.stElementContainer:has(> div.stButton) {
width: fit-content !important;
}
div.stButton {
width: 100% !important;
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
div.st-key-switch_mode {
display: flex !important;
flex-direction: column !important;
align-items: center !important;
}
div.st-key-switch_mode div.stButton {
width: auto !important;
}
div.st-key-switch_mode div.stButton > button {
background: transparent !important;
height: auto !important;
min-height: 0 !important;
padding: 6px 4px !important;
box-shadow: none !important;
}
div.st-key-switch_mode div.stButton > button p {
color: #4D45DF !important;
text-decoration: underline;
}
div.st-key-switch_mode div.stButton > button:hover {
background: transparent !important;
transform: none !important;
box-shadow: none !important;
}
div[data-testid="stCameraInput"] video, div[data-testid="stCameraInput"] img {
border-radius: 20px !important;
}
div[data-testid="stCameraInput"] button {
background: #4D45DF !important;
color: #FFFFFF !important;
border: none !important;
border-radius: 14px !important;
font-weight: 800 !important;
}
div[data-testid="stCameraInput"] button p, div[data-testid="stCameraInput"] button span {
color: #FFFFFF !important;
}
.steps {
display: flex;
gap: 10px;
flex-wrap: wrap;
margin-bottom: 18px;
}
.step {
flex: 1;
min-width: 150px;
display: flex;
align-items: center;
gap: 10px;
padding: 10px 12px;
border-radius: 14px;
background: #F1EFFF;
color: #29273F;
font-size: 13px;
font-weight: 700;
}
.step b {
width: 26px;
height: 26px;
border-radius: 50%;
background: #4D45DF;
color: #FFFFFF;
display: inline-flex;
align-items: center;
justify-content: center;
font-size: 13px;
flex: none;
}
.privacy {
margin-top: 14px;
color: #68667E;
font-size: 12px;
text-align: center;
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
.pct {
display: flex;
align-items: center;
gap: 12px;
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
.subs {
display: grid;
grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
gap: 18px;
margin-bottom: 22px;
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
.auth-title {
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


def inject_theme():
    """Call once at the top of every page, right after set_page_config."""
    st.markdown(CSS, unsafe_allow_html=True)
    st.html('<div class="bg-left"></div><div class="bg-right"></div>')


def esc(value):
    return html.escape("" if value is None else str(value))


def brand_html():
    return (
        '<div class="brand"><div class="brand-logo">🎓</div>'
        '<div class="brand-text"><span>SMART</span><span>ATTENDANCE</span></div></div>'
    )


def heading(title, sub="", light=False):
    cls = "sec-head light" if light else "sec-head"
    sub_html = f'<div class="sec-sub">{esc(sub)}</div>' if sub else ""
    st.html(f'<div class="{cls}"><div class="sec-title">{esc(title)}</div>{sub_html}</div>')


def empty_state(icon, title, text):
    st.html(
        f'<div class="empty"><div class="empty-icon">{icon}</div>'
        f'<div class="empty-title">{esc(title)}</div>'
        f'<div class="empty-text">{esc(text)}</div></div>'
    )


def stats_html(cards):
    """cards: dicts with label, value and either icon+bg or ring (a percentage)."""
    out = ""
    for c in cards:
        if c.get("ring") is not None:
            colour = "#FF6960" if c["ring"] < LOW_ATTENDANCE else "#4D45DF"
            visual = (
                f'<div class="ring" style="--p:{c["ring"]:.1f};--c:{colour}">'
                f'<span>{c["ring"]:.0f}%</span></div>'
            )
        else:
            visual = f'<div class="stat-chip" style="background:{c["bg"]}">{c["icon"]}</div>'
        out += (
            f'<div class="stat"><div><div class="stat-label">{esc(c["label"])}</div>'
            f'<div class="stat-value">{c["value"]}</div></div>{visual}</div>'
        )
    return f'<div class="stats">{out}</div>'


def footer():
    st.html('<div class="auth-footer">Smart Attendance <span class="heart">♥</span> for smarter classrooms</div>')
