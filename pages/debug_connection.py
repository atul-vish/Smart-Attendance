"""TEMPORARY page: shows what the deployed app sees. Delete it after fixing the problem."""
import os
import socket
from urllib.parse import urlparse

import streamlit as st

st.set_page_config(page_title="Debug connection")
st.title("Connection check")

try:
    names = sorted(st.secrets.keys())
except Exception as e:
    names = []
    st.error(f"No secrets file readable: {e}")
st.write("Secret names the app can see:", names)

url = ""
for n in ("SUPABASE_URL",):
    url = str(st.secrets.get(n, "") or os.getenv(n, ""))
st.write("SUPABASE_URL as Python sees it:", repr(url))
st.write("Length:", len(url))

host = urlparse(url.strip()).hostname or ""
st.write("Host used for lookup:", repr(host))
try:
    st.success(f"DNS ok: {socket.gethostbyname(host)}")
except Exception as e:
    st.error(f"DNS failed: {e}")

for n in ("SUPABASE_SECRET_KEY", "SUPABASE_SERVICE_KEY", "SUPABASE_KEY"):
    v = str(st.secrets.get(n, "") or "")
    st.write(n, "->", (v[:11] + "..." + f" ({len(v)} chars)") if v else "not set")

try:
    src = open("database/config.py", encoding="utf-8").read()
    st.write("database/config.py reads st.secrets:", "st.secrets" in src)
    st.write("database/config.py has a hard-coded supabase.co address:", "supabase.co" in src)
except Exception as e:
    st.write("Could not read database/config.py:", e)
