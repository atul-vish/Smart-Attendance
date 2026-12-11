from database.config import supabase
import bcrypt
import traceback


def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hased):
    return bcrypt.checkpw(pwd.encode(), hased.encode())


def check_teacher_exists(username):
    response = (
        supabase.table("teachers").select("username").eq("username", username).execute()
    )
    print(f"[check_teacher_exists] rows found for '{username}': {len(response.data)}")
    return len(response.data) > 0


def create_teacher(username, password, name):
    try:
        if not username or not name or not password:
            return False, "All fields are required."

        if check_teacher_exists(username):
            return False, "This username is already registered."

        data = {"username": username, "password": hash_pass(password), "name": name}
        insert_response = supabase.table("teachers").insert(data).execute()

        print(f"[create_teacher] insert response data: {insert_response.data}")

        if not insert_response.data:
            detail = (
                "Insert call finished but returned no data, so the row "
                "wasn't actually created. Double-check this app's "
                "SUPABASE_URL/KEY point at the exact project + branch "
                "you're viewing in the dashboard."
            )
            print(f"[create_teacher] {detail}")
            return False, detail

        return True, ""
    except Exception as e:
        detail = f"{type(e).__name__}: {e}"
        print(f"[create_teacher] {detail}")
        traceback.print_exc()
        return False, detail


def teacher_login(username, password):
    try:
        response = (
            supabase.table("teachers").select("*").eq("username", username).execute()
        )

        print(f"[teacher_login] rows found for '{username}': {len(response.data)}")

        if not response.data:
            return None, "no_matching_username"

        teacher = response.data[0]

        if check_pass(password, teacher["password"]):
            return teacher, ""

        return None, "wrong_password"

    except Exception as e:
        detail = f"{type(e).__name__}: {e}"
        print(f"[teacher_login] {detail}")
        traceback.print_exc()
        return None, detail
