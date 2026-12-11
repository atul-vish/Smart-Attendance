"""Face embedding + matching for Smart Attendance.

Used by the student Face ID pages (single face) and by the teacher's
group-photo attendance (many faces).

Embeddings are 128-number vectors from dlib (same as the `face_recognition` package). The
same model must create every stored vector, so all embedding creation goes
through this file.

Install (works on Windows, Linux and Streamlit Cloud, nothing to compile):
    pip install dlib-bin face_recognition_models "setuptools<81" numpy Pillow
(setuptools<81 is needed because face_recognition_models imports pkg_resources.)
"""

import io

import numpy as np

# Lower = stricter. face_recognition's own default is 0.6; 0.5 reduces the
# chance of one student being mistaken for another.
FACE_TOLERANCE = 0.5

# Group photos: matches within this distance of the limit are flagged so the
# teacher double-checks them.
BORDERLINE_MARGIN = 0.08

# Phone photos are 4000+ px wide. Shrinking to this keeps scanning fast while
# leaving most classroom faces large enough to detect.
MAX_SIDE = 2000


# ------------------------------------------------------------------
# library loading (the only place that touches dlib)
# ------------------------------------------------------------------


def _load_fr():
    try:
        from database import face_backend

        face_backend._get()  # loads dlib + model files now, so problems surface here
    except Exception as exc:
        raise RuntimeError(
            f"Face recognition could not be loaded ({exc}). Install it with: "
            'pip install dlib-bin face_recognition_models "setuptools<81" numpy Pillow'
        ) from exc
    return face_backend


def _locate_and_encode(rgb, upsample):
    """RGB numpy image -> (boxes, encodings). boxes are (top, right, bottom, left)."""
    fr = _load_fr()
    boxes = fr.face_locations(rgb, number_of_times_to_upsample=upsample)
    encodings = fr.face_encodings(rgb, boxes) if boxes else []
    return boxes, encodings


# ------------------------------------------------------------------
# single face (student login / registration)
# ------------------------------------------------------------------


def get_embedding(image_bytes):
    """Return (embedding_list, None) on success, or (None, error_code).

    error_code is one of: "no_face", "multiple_faces", "bad_image".
    Raises RuntimeError if dlib or its model files are not installed.
    """
    fr = _load_fr()

    try:
        from PIL import Image

        image = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB"))
    except Exception:
        return None, "bad_image"

    locations = fr.face_locations(image)
    if len(locations) == 0:
        return None, "no_face"
    if len(locations) > 1:
        return None, "multiple_faces"

    encoding = fr.face_encodings(image, locations)[0]
    return encoding.tolist(), None


def find_match(embedding, students, tolerance=FACE_TOLERANCE):
    """Find the closest stored face.

    students: rows with "face_embedding" (list of floats).
    Returns (student_row_or_None, best_distance_or_None). A row is returned
    only when its distance is within `tolerance`.
    """
    query = np.asarray(embedding, dtype=float)
    best, best_dist = None, None

    for student in students:
        known = student.get("face_embedding")
        if not known or len(known) != len(query):
            continue
        dist = float(np.linalg.norm(np.asarray(known, dtype=float) - query))
        if best_dist is None or dist < best_dist:
            best, best_dist = student, dist

    if best is not None and best_dist <= tolerance:
        return best, best_dist
    return None, best_dist


# ------------------------------------------------------------------
# group photo (teacher attendance)
# ------------------------------------------------------------------


def detect_faces(image_bytes, upsample=1, max_side=MAX_SIDE):
    """Find every face in a photo.

    Returns (faces, pil_image, error). `faces` is a list of
    {"box": (top, right, bottom, left), "embedding": [...]} with boxes in the
    coordinates of the returned (possibly shrunken) `pil_image`.
    error is None, "bad_image" or "no_face".
    """
    try:
        from PIL import Image, ImageOps

        img = Image.open(io.BytesIO(image_bytes))
        img = ImageOps.exif_transpose(img).convert("RGB")  # phones store rotation in EXIF
        if max(img.size) > max_side:
            ratio = max_side / max(img.size)
            img = img.resize(
                (round(img.width * ratio), round(img.height * ratio)),
                Image.Resampling.LANCZOS,
            )
    except Exception:
        return None, None, "bad_image"

    boxes, encodings = _locate_and_encode(np.asarray(img), upsample)
    faces = [{"box": tuple(int(v) for v in b), "embedding": np.asarray(e).tolist()} for b, e in zip(boxes, encodings)]
    if not faces:
        return [], img, "no_face"
    return faces, img, None


def match_group(face_embeddings, students, tolerance=FACE_TOLERANCE):
    """One-to-one matching of detected faces to students.

    Each face can belong to at most one student and each student can be
    matched to at most one face. The closest pairs are settled first, so two
    similar-looking students never both claim the same face.

    Returns {face_index: (student_row, distance)}.
    """
    candidates = [s for s in students if s.get("face_embedding")]
    if not len(face_embeddings) or not candidates:
        return {}

    faces = np.asarray(face_embeddings, dtype=float)
    dim = faces.shape[1]
    candidates = [s for s in candidates if len(s["face_embedding"]) == dim]
    if not candidates:
        return {}

    known = np.asarray([s["face_embedding"] for s in candidates], dtype=float)
    dist = np.linalg.norm(faces[:, None, :] - known[None, :, :], axis=2)  # faces x students

    pairs = sorted(
        (float(dist[i, j]), int(i), int(j)) for i, j in np.argwhere(dist <= tolerance)
    )
    used_faces, used_students, matches = set(), set(), {}
    for d, i, j in pairs:
        if i in used_faces or j in used_students:
            continue
        used_faces.add(i)
        used_students.add(j)
        matches[i] = (candidates[j], d)
    return matches


def _annotate(img, items):
    """Draw boxes + names on a copy of `img`; returns JPEG bytes.

    items: list of ((top, right, bottom, left), label, matched)
    """
    from PIL import ImageDraw, ImageFont

    canvas = img.copy()
    draw = ImageDraw.Draw(canvas)
    line = max(2, canvas.width // 500)
    size = max(12, canvas.width // 70)
    try:
        font = ImageFont.load_default(size=size)
    except TypeError:  # very old Pillow
        font = ImageFont.load_default()

    for (top, right, bottom, left), label, matched in items:
        colour = (34, 160, 90) if matched else (255, 105, 96)
        draw.rectangle([left, top, right, bottom], outline=colour, width=line)
        text = label if len(label) <= 20 else label[:19] + "…"
        tb = draw.textbbox((0, 0), text, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        pad = max(2, size // 5)
        y0 = max(0, top - th - 2 * pad)
        draw.rectangle([left, y0, left + tw + 2 * pad, y0 + th + 2 * pad], fill=colour)
        draw.text((left + pad, y0 + pad - tb[1]), text, fill=(255, 255, 255), font=font)

    buf = io.BytesIO()
    canvas.save(buf, "JPEG", quality=85)
    return buf.getvalue()


def analyze_group_photo(image_bytes, roster, tolerance=FACE_TOLERANCE, upsample=1):
    """Scan a class photo and work out who is in it.

    roster: students enrolled in the class (student_id, name, face_embedding).
    Returns (result, error). error is None, "bad_image" or "no_face".
    Raises RuntimeError if the face library is missing.

    result = {
        "n_faces": faces found in the photo,
        "matches": {student_id: distance}   # students recognised in the photo
        "unknown_faces": faces that matched nobody in this class,
        "no_face_on_file": [student_id]     # enrolled but never registered a face
        "annotated_jpeg": bytes,
        "tolerance": float,
    }
    """
    faces, img, error = detect_faces(image_bytes, upsample=upsample)
    if error:
        return None, error

    matched = match_group([f["embedding"] for f in faces], roster, tolerance)

    items = []
    for idx, face in enumerate(faces):
        if idx in matched:
            items.append((face["box"], matched[idx][0]["name"], True))
        else:
            items.append((face["box"], "Unknown", False))

    return {
        "n_faces": len(faces),
        "matches": {student["student_id"]: dist for student, dist in matched.values()},
        "unknown_faces": len(faces) - len(matched),
        "no_face_on_file": [s["student_id"] for s in roster if not s.get("face_embedding")],
        "annotated_jpeg": _annotate(img, items),
        "tolerance": tolerance,
    }, None
