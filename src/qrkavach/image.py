"""Image side: find every QR code in a picture and measure its structure.

Decoding uses OpenCV's multi-QR detector. After each pass the codes already
found are painted over and the image is scanned again, which finds a second,
partly covered code (a sticker pasted over a shop's QR) more often than one
pass does. pyzbar is used as a fallback when it and the zbar library exist.
"""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from .rules import Reason

STRUCTURE_CAP = 20


@dataclass
class Code:
    text: str
    points: np.ndarray  # 4x2 corner points in image pixels


def load_image(path: str) -> np.ndarray:
    data = np.fromfile(path, dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"cannot read image: {path}")
    return img


def _gray(img: np.ndarray) -> np.ndarray:
    g = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    if max(h, w) > 1600:
        s = 1600 / max(h, w)
        g = cv2.resize(g, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    return g


def _opencv_pass(g: np.ndarray) -> list[Code]:
    det = cv2.QRCodeDetector()
    out: list[Code] = []
    try:
        ok, texts, pts, _ = det.detectAndDecodeMulti(g)
    except cv2.error:
        ok, texts, pts = False, [], None
    if ok and pts is not None:
        for t, p in zip(texts, pts):
            if t:
                out.append(Code(t, np.asarray(p, dtype=np.float32).reshape(4, 2)))
    if not out:
        t, p, _ = det.detectAndDecode(g)
        if t and p is not None:
            out.append(Code(t, np.asarray(p, dtype=np.float32).reshape(4, 2)))
    return out


def _pyzbar_pass(g: np.ndarray) -> list[Code]:
    try:
        from pyzbar import pyzbar  # optional
    except Exception:
        return []
    out = []
    for r in pyzbar.decode(g):
        if r.type != "QRCODE":
            continue
        pts = np.array([[p.x, p.y] for p in r.polygon][:4], dtype=np.float32)
        if len(pts) == 4:
            out.append(Code(r.data.decode("utf-8", "replace"), pts))
    return out


def decode(img: np.ndarray, max_codes: int = 4) -> list[Code]:
    g = _gray(img)
    found: list[Code] = []
    work = g.copy()
    for _ in range(max_codes):
        new = [c for c in _opencv_pass(work) if c.text not in {f.text for f in found}]
        if not new:
            enhanced = cv2.createCLAHE(2.0, (8, 8)).apply(work)
            new = [c for c in _opencv_pass(enhanced) + _pyzbar_pass(work)
                   if c.text not in {f.text for f in found}]
        if not new:
            break
        found.extend(new)
        for c in new:  # paint over what we found, then look again
            centre = c.points.mean(axis=0)
            poly = (centre + (c.points - centre) * 1.08).astype(np.int32)
            cv2.fillConvexPoly(work, poly, 255)
    if not found:
        found = _pyzbar_pass(g)
    # Points are in the (possibly resized) grey image; scale back.
    h, w = (img.shape[:2])
    s = w / g.shape[1]
    for c in found:
        c.points = c.points * s
    return found


def _module_grid(g: np.ndarray, pts: np.ndarray) -> tuple[int, np.ndarray] | None:
    """Warp the code to a square and pick the version whose timing pattern fits best."""
    best = None
    for v in range(1, 21):
        n = 17 + 4 * v
        size = n * 8
        dst = np.array([[0, 0], [size, 0], [size, size], [0, size]], dtype=np.float32)
        m = cv2.getPerspectiveTransform(pts.astype(np.float32), dst)
        warped = cv2.warpPerspective(g, m, (size, size), borderValue=255)
        centres = warped[4::8, 4::8][:n, :n]
        grid = (centres < 128).astype(np.uint8)
        if grid.shape != (n, n):
            continue
        row = grid[6, 8:n - 8]
        col = grid[8:n - 8, 6]
        expect = (np.arange(len(row)) % 2 == 0).astype(np.uint8)
        fit = ((row == expect).mean() + (col == expect).mean()) / 2
        if best is None or fit > best[0] + 1e-9:
            best = (fit, v, grid)
    if best is None or best[0] < 0.8:
        return None
    return best[1], best[2]


def _quiet_zone_modules(g: np.ndarray, pts: np.ndarray, module_px: float) -> float:
    x0, y0 = pts.min(axis=0)
    x1, y1 = pts.max(axis=0)
    h, w = g.shape
    margins = []
    for side in ("l", "r", "t", "b"):
        d = 0
        while d < 12 * module_px:
            d += 1
            if side == "l":
                x = int(x0 - d)
                if x < 0: break
                strip = g[int(y0):int(y1), x]
            elif side == "r":
                x = int(x1 + d)
                if x >= w: break
                strip = g[int(y0):int(y1), x]
            elif side == "t":
                y = int(y0 - d)
                if y < 0: break
                strip = g[y, int(x0):int(x1)]
            else:
                y = int(y1 + d)
                if y >= h: break
                strip = g[y, int(x0):int(x1)]
            if strip.size and strip.min() < 100:
                break
        margins.append(d / module_px)
    return float(min(margins))


@dataclass
class Structure:
    version: int | None
    dark_ratio: float | None
    quiet_zone: float | None
    payload_len: int


def measure(img: np.ndarray, code: Code) -> Structure:
    g = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    fit = _module_grid(g, code.points)
    if not fit:
        return Structure(None, None, None, len(code.text))
    v, grid = fit
    n = 17 + 4 * v
    side = float(np.linalg.norm(code.points[1] - code.points[0]))
    return Structure(v, float(grid.mean()), _quiet_zone_modules(g, code.points, side / n),
                     len(code.text))


def structure_score(structs: list[Structure], n_codes: int,
                    stray: int = 0) -> tuple[int, list[Reason], bool]:
    """Up to 5 points for outlier traits, 15 for two or more codes in one image
    (or, v1.1, for two or more corner squares that belong to no decoded code)."""
    reasons: list[Reason] = []
    outlier = 0
    for s in structs[:1]:
        if s.version and s.version >= 10:
            outlier += 2
            reasons.append(Reason("S1", 2, "s_version", {"v": s.version}))
        if s.payload_len > 250:
            outlier += 2
            reasons.append(Reason("S2", 2, "s_length", {"n": s.payload_len}))
        if s.dark_ratio is not None and not 0.3 <= s.dark_ratio <= 0.7:
            outlier += 1
            reasons.append(Reason("S3", 1, "s_dark", {"r": round(s.dark_ratio, 2)}))
        if s.quiet_zone is not None and s.quiet_zone < 1.5:
            outlier += 1
            reasons.append(Reason("S4", 1, "s_quiet", {}))
    outlier = min(outlier, 5)
    tamper = n_codes >= 2 or stray >= 2
    score = outlier
    if n_codes >= 2:
        score += 15
        reasons.append(Reason("T1", 15, "tamper", {"n": n_codes}))
    elif stray >= 2:
        score += 15
        reasons.append(Reason("T2", 15, "tamper_partial", {"n": stray}))
    return min(score, STRUCTURE_CAP), reasons, tamper


# --- v1.1: stray finder patterns -------------------------------------------
# Every QR has three 7x7 corner squares whose scan line reads dark:light:dark:light:dark
# in the ratio 1:1:3:1:1. Corner squares that lie outside every decoded code mean part
# of another QR is still visible, even when it is too covered to decode.

def _runs(line: np.ndarray):
    """Run-length encode a boolean line -> list of (start, length, value)."""
    change = np.flatnonzero(np.diff(line.astype(np.int8))) + 1
    starts = np.concatenate(([0], change))
    lengths = np.diff(np.concatenate((starts, [len(line)])))
    return list(zip(starts.tolist(), lengths.tolist(), line[starts].tolist()))


def _ratio_ok(w) -> bool:
    total = sum(w)
    if total < 7:
        return False
    m = total / 7.0
    return (abs(w[0] - m) < m * 0.6 and abs(w[1] - m) < m * 0.6 and abs(w[2] - 3 * m) < m * 1.2
            and abs(w[3] - m) < m * 0.6 and abs(w[4] - m) < m * 0.6)


def _vertical_ok(dark: np.ndarray, cx: int, cy: int, total: int) -> bool:
    col = dark[:, cx]
    if not col[cy]:
        return False
    def walk(step):
        y, widths = cy, []
        for want in (True, False, True):
            n = 0
            while 0 <= y < len(col) and col[y] == want:
                n += 1
                y += step
            widths.append(n)
        return widths
    up, down = walk(-1), walk(1)
    w = [up[2], up[1], up[0] + down[0] - 1, down[1], down[2]]
    return _ratio_ok(w) and abs(sum(w) - total) < total * 0.4


def find_finders(gray: np.ndarray) -> list[tuple[float, float, float]]:
    """Return (x, y, size) for each finder-pattern-like square in the image."""
    _, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    dark = bw < 128
    hits = []
    for y in range(0, dark.shape[0], 2):
        r = _runs(dark[y])
        for i in range(len(r) - 4):
            if not r[i][2]:
                continue
            w = [r[i + k][1] for k in range(5)]
            if _ratio_ok(w):
                cx = r[i + 2][0] + r[i + 2][1] // 2
                if _vertical_ok(dark, cx, y, sum(w)):
                    hits.append((float(cx), float(y), float(sum(w))))
    clusters: list[list] = []  # merge hits on the same square
    for x, y, s in hits:
        for c in clusters:
            if abs(c[0] / c[3] - x) < s / 2 and abs(c[1] / c[3] - y) < s / 2:
                c[0] += x; c[1] += y; c[2] += s; c[3] += 1
                break
        else:
            clusters.append([x, y, s, 1])
    return [(c[0] / c[3], c[1] / c[3], c[2] / c[3]) for c in clusters if c[3] >= 2]


def stray_finders(img: np.ndarray, codes: list[Code]) -> int:
    """Count corner squares that belong to no decoded code."""
    g = _gray(img)
    s = g.shape[1] / img.shape[1]
    quads = []
    for c in codes:
        p = c.points * s
        centre = p.mean(axis=0)
        quads.append((centre + (p - centre) * 1.1).astype(np.float32).reshape(-1, 1, 2))
    n = 0
    for x, y, _ in find_finders(g):
        if all(cv2.pointPolygonTest(q, (x, y), False) < 0 for q in quads):
            n += 1
    return n
