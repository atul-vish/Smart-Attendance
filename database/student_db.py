"""Student-side database helpers (kept separate from database/db.py)."""

from database.config import supabase


def get_students_with_faces():
    """All students that have a stored face embedding."""
    res = supabase.table("students").select("student_id, name, face_embedding").execute()
    return [s for s in (res.data or []) if s.get("face_embedding")]


def create_student(name, embedding):
    """Insert a student with their face embedding. Returns (ok, row_or_error)."""
    try:
        res = (
            supabase.table("students")
            .insert({"name": name, "face_embedding": embedding})
            .execute()
        )
        if not res.data:
            return False, "Insert finished but returned no row. Check your Supabase key / RLS."
        return True, res.data[0]
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def get_student(student_id):
    res = (
        supabase.table("students")
        .select("student_id, name")
        .eq("student_id", student_id)
        .execute()
    )
    return res.data[0] if res.data else None


def get_enrolled_subjects(student_id):
    """Subjects the student is enrolled in, each with a 'teacher_name' key."""
    links = (
        supabase.table("subject_students")
        .select("subject_id")
        .eq("student_id", student_id)
        .execute()
        .data
        or []
    )
    subject_ids = [row["subject_id"] for row in links]
    if not subject_ids:
        return []

    subjects = (
        supabase.table("subjects")
        .select("*")
        .in_("subject_id", subject_ids)
        .order("subject_id")
        .execute()
        .data
        or []
    )

    teacher_ids = sorted({s["teacher_id"] for s in subjects if s.get("teacher_id")})
    teacher_names = {}
    if teacher_ids:
        teachers = (
            supabase.table("teachers")
            .select("teacher_id, name")
            .in_("teacher_id", teacher_ids)
            .execute()
            .data
            or []
        )
        teacher_names = {t["teacher_id"]: t["name"] for t in teachers}

    for s in subjects:
        s["teacher_name"] = teacher_names.get(s.get("teacher_id"))
    return subjects


def get_student_logs(student_id):
    res = (
        supabase.table("attendance_logs")
        .select("id, timestamp, subject_id, is_present")
        .eq("student_id", student_id)
        .execute()
    )
    return res.data or []


def get_subject_by_code(code):
    """Subject (with 'teacher_name') for a join code, or None."""
    if not code:
        return None
    try:
        rows = supabase.table("subjects").select("*").eq("join_code", code).execute().data or []
    except Exception:
        return None  # join_code column missing or DB unreachable
    if not rows:
        return None
    subject = rows[0]
    teacher = None
    if subject.get("teacher_id"):
        res = (
            supabase.table("teachers")
            .select("name")
            .eq("teacher_id", subject["teacher_id"])
            .execute()
            .data
        )
        teacher = res[0]["name"] if res else None
    subject["teacher_name"] = teacher
    return subject


def join_subject(student_id, subject_id):
    """Enroll the student. Returns 'joined', 'already' or an error string starting with 'error:'."""
    try:
        existing = (
            supabase.table("subject_students")
            .select("subject_id")
            .eq("subject_id", subject_id)
            .eq("student_id", student_id)
            .execute()
            .data
        )
        if existing:
            return "already"
        supabase.table("subject_students").insert(
            {"subject_id": subject_id, "student_id": student_id}
        ).execute()
        return "joined"
    except Exception as e:
        return f"error: {e}"
