"""Database helpers for taking and saving attendance (teacher side)."""

from datetime import date, datetime, time, timedelta, timezone

import streamlit as st

from database import join_service
from database.config import supabase

# Reads are cached so switching pages and ticking checkboxes does not hit the
# database every time. Any write calls invalidate(); the TTL only matters when
# data is changed from somewhere else (e.g. a student registering a face).
CACHE_SECONDS = 30
cached = st.cache_data(ttl=CACHE_SECONDS, show_spinner=False)


def invalidate():
    """Drop every cached read. Call after any insert/delete."""
    st.cache_data.clear()


def _utc_z(dt):
    """aware datetime -> '2026-12-10T08:30:00.000000Z' (no '+' to trip up URLs)."""
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _day_bounds(day):
    """Start/end of a calendar day in the teacher's local timezone."""
    start = datetime.combine(day, time.min).astimezone()  # naive -> local time, DST-aware
    return start, start + timedelta(days=1)


@cached
def get_teacher(username):
    res = (
        supabase.table("teachers")
        .select("teacher_id, name, username")
        .eq("username", username)
        .execute()
    )
    return res.data[0] if res.data else None


@cached
def get_teacher_subjects(teacher_id):
    res = (
        supabase.table("subjects")
        .select("*")
        .eq("teacher_id", teacher_id)
        .order("subject_id")
        .execute()
    )
    return res.data or []


@cached
@cached
def get_enrollments(subject_ids):
    if not subject_ids:
        return []
    return (
        supabase.table("subject_students")
        .select("subject_id, student_id")
        .in_("subject_id", list(subject_ids))
        .execute()
        .data
        or []
    )


@cached
def get_students(student_ids=None):
    """Names only (no face data). student_ids=None means every student."""
    query = supabase.table("students").select("student_id, name")
    if student_ids is not None:
        if not student_ids:
            return []
        query = query.in_("student_id", list(student_ids))
    return query.order("name").execute().data or []


@cached
def get_logs(subject_ids):
    if not subject_ids:
        return []
    return (
        supabase.table("attendance_logs")
        .select("id, timestamp, subject_id, student_id, is_present")
        .in_("subject_id", list(subject_ids))
        .execute()
        .data
        or []
    )


@cached
def get_roster(subject_id):
    """Students enrolled in a subject, with their stored face embedding."""
    links = (
        supabase.table("subject_students")
        .select("student_id")
        .eq("subject_id", subject_id)
        .execute()
        .data
        or []
    )
    ids = [row["student_id"] for row in links]
    if not ids:
        return []
    students = (
        supabase.table("students")
        .select("student_id, name, face_embedding")
        .in_("student_id", ids)
        .execute()
        .data
        or []
    )
    return sorted(students, key=lambda s: (s.get("name") or "").lower())


@cached
def get_day_logs(subject_id, day):
    """Attendance rows already saved for this subject on this calendar day."""
    start, end = _day_bounds(day)
    res = (
        supabase.table("attendance_logs")
        .select("id, student_id, is_present, timestamp")
        .eq("subject_id", subject_id)
        .gte("timestamp", _utc_z(start))
        .lt("timestamp", _utc_z(end))
        .execute()
    )
    return res.data or []


def save_attendance(subject_id, day, present_by_student, replace_ids=None):
    """Save one attendance sheet.

    present_by_student: {student_id: True/False}, one entry per enrolled student.
    replace_ids: ids of an earlier sheet for the same day to replace. The new
    rows are written FIRST and the old ones removed after, so a failure part-way
    can leave duplicates but never loses attendance.

    Returns (ok, message).
    """
    if not present_by_student:
        return False, "There are no students to save."

    today = date.today()
    if day > today:
        return False, "Attendance cannot be saved for a future date."
    when = datetime.now().astimezone() if day == today else datetime.combine(day, time(12, 0)).astimezone()
    stamp = _utc_z(when)

    rows = [
        {
            "subject_id": subject_id,
            "student_id": student_id,
            "is_present": bool(is_present),
            "timestamp": stamp,
        }
        for student_id, is_present in present_by_student.items()
    ]

    try:
        res = supabase.table("attendance_logs").insert(rows).execute()
        if not res.data or len(res.data) != len(rows):
            return False, "The database did not confirm every row was saved. Please check and try again."
        if replace_ids:
            supabase.table("attendance_logs").delete().in_("id", list(replace_ids)).execute()
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"

    invalidate()
    present = sum(1 for r in rows if r["is_present"])
    return True, f"Saved: {present} present, {len(rows) - present} absent."


# ---------------- JOIN CODES ----------------


def _set_join_code(subject_id):
    """Store a fresh unique code on the subject and return it (None if it kept colliding)."""
    for _ in range(6):
        code = join_service.new_code()
        try:
            res = (
                supabase.table("subjects")
                .update({"join_code": code})
                .eq("subject_id", subject_id)
                .execute()
            )
        except Exception as e:
            if "duplicate" in str(e).lower() or "23505" in str(e):
                continue  # code already used by another subject: draw again
            raise
        if res.data:
            return code
    return None


def ensure_join_codes(subjects):
    """Give every subject without a code one. Mutates and returns the list.

    A subject dict with no 'join_code' key at all means the column does not
    exist yet (migration not run) - those are left alone.
    """
    changed = False
    for s in subjects:
        if "join_code" in s and not s["join_code"]:
            s["join_code"] = _set_join_code(s["subject_id"])
            changed = True
    if changed:
        invalidate()
    return subjects


def regenerate_join_code(subject_id):
    """Replace the code (the old QR stops working). Returns the new code or None."""
    code = _set_join_code(subject_id)
    invalidate()
    return code
