"""Supabase client. Reads keys from Streamlit secrets (deployed), then environment
variables / a local .env file (your laptop). Nothing secret is ever written in code."""

import os

import streamlit as st
from supabase import create_client

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def _setting(*names):
    for name in names:
        try:
            value = st.secrets.get(name)
        except Exception:  # no secrets file on this machine
            value = None
        value = value or os.getenv(name)
        if value:
            return str(value).strip()
    return None


SUPABASE_URL = _setting("SUPABASE_URL")
SUPABASE_KEY = _setting("SUPABASE_SECRET_KEY", "SUPABASE_SERVICE_KEY", "SUPABASE_KEY")

if SUPABASE_KEY and SUPABASE_KEY.startswith(("sb_publishable_", "eyJ")) and not SUPABASE_KEY.startswith("sb_secret_"):
    # A publishable/anon key obeys row-level security, so inserts fail with error 42501.
    st.warning("The Supabase key in use is not a secret key (it should start with sb_secret_). Inserts may fail with error 42501.")

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Database is not configured. Add SUPABASE_URL and SUPABASE_KEY to the app's Secrets.")
    st.stop()




def _is_public_key(key):
    """True for the publishable/anon key, which cannot write to your tables (RLS error 42501)."""
    if key.startswith("sb_publishable_"):
        return True
    try:  # legacy JWT keys carry their role inside
        import base64
        import json

        payload = key.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload)).get("role") == "anon"
    except Exception:
        return False


if _is_public_key(SUPABASE_KEY):
    st.error(
        "SUPABASE_KEY is the public (publishable/anon) key. Use the SECRET key "
        "(starts with sb_secret_) from Supabase -> Project Settings -> API Keys."
    )
    st.stop()


@st.cache_resource(show_spinner=False)
def _client():
    return create_client(SUPABASE_URL, SUPABASE_KEY)


supabase = _client()
