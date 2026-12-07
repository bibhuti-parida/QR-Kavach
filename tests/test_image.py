"""End-to-end on generated pictures: decode, structure layer, sticker checks."""
import numpy as np
import pytest

qrcode = pytest.importorskip("qrcode")
from PIL import Image

from qrkavach import analyze_image

GOOD = "upi://pay?pa=rameshkirana@okaxis&pn=Ramesh%20Kirana%20Store"
FAKE = "upi://pay?pa=rahul45@ybl&pn=Ramesh%20Kirana%20Store"


def qr(text, box=8):
    q = qrcode.QRCode(box_size=box, border=4)
    q.add_data(text)
    return q.make_image().convert("RGB")


def bgr(im):
    return np.array(im)[:, :, ::-1].copy()


def test_single_genuine_qr_is_green():
    r = analyze_image(bgr(qr(GOOD)))
    assert r.verdict == "green" and r.codes[0].fields["pa"] == "rameshkirana@okaxis"


def test_two_readable_codes_force_amber():
    a, b = qr(GOOD), qr(FAKE)
    canvas = Image.new("RGB", (a.width + b.width + 40, max(a.height, b.height) + 20), "white")
    canvas.paste(a, (0, 0)); canvas.paste(b, (a.width + 40, 0))
    r = analyze_image(bgr(canvas))
    assert len(r.codes) == 2 and r.verdict == "amber"
    assert any(x.rule == "T1" for x in r.reasons)


def test_partly_hidden_code_found_by_finder_check():
    a, b = qr(GOOD), qr(FAKE, box=7)
    canvas = Image.new("RGB", (a.width + b.width, a.height + 20), "white")
    canvas.paste(a, (0, 0))
    canvas.paste(b, (int(a.width * 0.55), 30))  # covers the original's right-hand corner
    img = bgr(canvas)
    r11 = analyze_image(img)
    r10 = analyze_image(img, finder_check=False)
    assert r11.verdict == "amber" and any(x.rule == "T2" for x in r11.reasons)
    assert r10.verdict == "green"


def test_blank_image_has_no_verdict():
    r = analyze_image(np.full((200, 200, 3), 255, np.uint8))
    assert r.verdict == "none"
