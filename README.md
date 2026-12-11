# 🎓 Smart Attendance

AI-powered attendance system with face recognition. Teachers take attendance from a single class photo or by hand, and students check their own attendance with Face ID.

Built with **Streamlit**, **Python**, **Supabase** and **dlib** face recognition.

## Features

**For teachers**
- 📷 **Group-photo attendance**: upload one photo of the class, the system finds every face, matches it to the students enrolled in that class and section, and marks them present or absent.
- ✅ **Review before saving**: tick or untick any student, with low-confidence matches flagged.
- ✍️ **Manual attendance**: mark students by hand, with "mark all present/absent" shortcuts.
- 📊 **Dashboard**: subject cards, daily attendance chart, low-attendance alerts, records table and CSV export.
- 🔳 **QR join codes**: every subject gets its own unique QR code. Students scan it to join the subject.

**For students**
- 🙂 **Face ID login**: sign in with a webcam or phone photo, no password.
- 📚 **Personal dashboard**: attendance per subject, history, and how many classes you can still miss while staying above 75%.
- 📲 **Join by QR or code**: scan the teacher's QR code or type the join code.

## How it works

1. A student registers once. A 128-number face signature is stored, not the photo.
2. For a group photo, faces are detected (HOG), encoded with dlib, and matched one-to-one against the enrolled students of the chosen subject.
3. The teacher reviews the result and saves. Attendance is stored in Supabase.

Photos are processed in memory and are not stored.

## Tech stack

| Area | Tools |
|---|---|
| App | Streamlit (multipage) |
| Database | Supabase (PostgreSQL) |
| Face recognition | dlib via `face_recognition_models` |
| Data and charts | pandas, Altair |
| QR codes | qrcode, Pillow |
| Auth | bcrypt (teachers), Face ID (students) |

## Run locally

```bash
git clone https://github.com/<your-username>/smart-attendance.git
cd smart-attendance
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` (see `.streamlit/secrets.toml.example`):

```toml
SUPABASE_URL = "https://YOUR-PROJECT.supabase.co"
SUPABASE_KEY = "sb_secret_..."
APP_URL = "http://localhost:8501"
```

Create the tables in Supabase (`teachers`, `students`, `subjects`, `subject_students`, `attendance_logs`) and run `add_join_code.sql`, then:

```bash
streamlit run app.py
```

## Deploy

Deployed on Streamlit Community Cloud. See `DEPLOY.md`.

## Notes and limitations

- Group-photo accuracy depends on photo quality. Use a front-facing, well-lit, high-resolution photo, and always review the result before saving.
- Students need a registered face before they can be recognised from a photo.
- The server uses a Supabase secret key. Never commit it.

## Author

**Atul Vishwakarma** — B.Tech AI student, SAGE University Indore
