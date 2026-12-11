"""Join codes + QR images for subjects.

Every subject gets its own random join code (stored in subjects.join_code).
The QR image encodes a link to the student page with that code:

    https://<your-app>/student?join=ABCD2345

Scanning it opens Face ID login, then the student is added to the subject.
"""

import io
import re
import secrets
from urllib.parse import quote

# No 0/O, 1/I/L: codes are read aloud and typed by hand too.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
CODE_LENGTH = 8
STUDENT_PAGE = "student"

MIGRATION_SQL = (
    "ALTER TABLE subjects ADD COLUMN IF NOT EXISTS join_code TEXT;\n"
    "CREATE UNIQUE INDEX IF NOT EXISTS subjects_join_code_key ON subjects (join_code);\n"
    "NOTIFY pgrst, 'reload schema';"
)


def new_code():
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))


def normalize_code(text):
    """'abcd-2345 ' -> 'ABCD2345'. Returns '' if nothing usable is left."""
    return re.sub(r"[^A-Z0-9]", "", (text or "").upper())


def pretty_code(code):
    return f"{code[:4]}-{code[4:]}" if code and len(code) == CODE_LENGTH else (code or "")


def join_url(base_url, code):
    base = (base_url or "").strip().rstrip("/")
    if base and not re.match(r"^https?://", base, re.I):
        base = "http://" + base
    return f"{base}/{STUDENT_PAGE}?join={quote(code)}"


def is_local_address(base_url):
    """True when phones on other networks cannot open this address."""
    return bool(re.search(r"//(localhost|127\.|0\.0\.0\.0)", (base_url or "").lower() + "//"))


def _font(size, bold=False):
    from PIL import ImageFont

    names = (
        ["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["arial.ttf", "DejaVuSans.ttf"]
    )
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def make_qr_png(url, title="", subtitle="", code=""):
    """PNG with the QR in site colours and the class name + code printed under it,
    so the picture is self-explanatory when shared on WhatsApp or printed."""
    import qrcode
    from PIL import Image, ImageDraw

    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=12, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#2B2780", back_color="#FFFFFF").convert("RGB")

    pad, w = 40, qr_img.width + 80
    lines = [(title, _font(34, True), "#29273F"), (subtitle, _font(24), "#68667E")]
    if code:
        lines.append((f"Join code  {pretty_code(code)}", _font(30, True), "#4D45DF"))
    lines = [ln for ln in lines if ln[0]]

    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    # Shrink long lines to fit; as a last resort cut them with an ellipsis.
    fitted = []
    for text, font, colour in lines:
        bold = colour != "#68667E"
        size = font.size
        while probe.textlength(text, font=font) > w - 2 * pad and size > 20:
            size -= 2
            font = _font(size, bold=bold)
        while probe.textlength(text, font=font) > w - 2 * pad and len(text) > 4:
            text = text[:-2].rstrip() + "…" if not text.endswith("…") else text[:-2].rstrip() + "…"
        fitted.append((text, font, colour))

    text_h = sum(int(f.size * 1.5) for _, f, _ in fitted) + (pad if fitted else 0)
    card = Image.new("RGB", (w, pad + qr_img.height + text_h + pad // 2), "#FFFFFF")
    card.paste(qr_img, ((w - qr_img.width) // 2, pad // 2))
    draw = ImageDraw.Draw(card)
    y = pad // 2 + qr_img.height + pad // 2
    for text, font, colour in fitted:
        draw.text((w / 2, y), text, font=font, fill=colour, anchor="mt")
        y += int(font.size * 1.5)

    out = io.BytesIO()
    card.save(out, format="PNG", optimize=True)
    return out.getvalue()
