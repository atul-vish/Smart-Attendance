"""Run:  python check_db.py   (from the project folder) - tells you exactly what is wrong."""
import json, base64, os, socket, sys
from urllib.parse import urlparse

try:
    import tomllib
    cfg = tomllib.load(open(".streamlit/secrets.toml", "rb"))
except Exception:
    cfg = {}
try:
    from dotenv import load_dotenv; load_dotenv()
except Exception:
    pass
get = lambda *n: next((str(cfg.get(k) or os.getenv(k)).strip() for k in n if cfg.get(k) or os.getenv(k)), "")
url, key = get("SUPABASE_URL"), get("SUPABASE_SECRET_KEY", "SUPABASE_SERVICE_KEY", "SUPABASE_KEY")
print("URL :", url or "MISSING"); print("KEY :", (key[:14] + "...") if key else "MISSING")
host = urlparse(url).hostname or ""
if not url.startswith("https://") or not host.endswith(".supabase.co"):
    print("-> URL should look like https://abcdxyz.supabase.co (no /rest/v1, no spaces, no quotes)")
if not host:
    print("-> SUPABASE_URL is missing or not a valid address."); sys.exit()
try:
    print("DNS :", socket.gethostbyname(host), "(ok)")
except Exception as e:
    print("DNS : FAILED", e, "\n-> Your computer cannot find that address: check internet/VPN/DNS, or the URL is wrong/typo, or the Supabase project is paused (resume it in the dashboard).")
    sys.exit()
if key.startswith("sb_publishable_") or key.startswith("eyJ") and json.loads(base64.urlsafe_b64decode(key.split(".")[1] + "==")).get("role") == "anon":
    print("-> This is the PUBLIC key. Use the sb_secret_ key.")
try:
    from supabase import create_client
    r = create_client(url, key).table("students").select("student_id").limit(1).execute()
    print("QUERY: ok,", len(r.data), "row(s) read")
except Exception as e:
    print("QUERY: FAILED", e)
