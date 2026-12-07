"""Payload layer: classify a decoded QR body and score it with explainable rules.

Every rule returns a Reason(rule, points, key, params). `key` names a message in
messages.py, so the same reason can be shown in English, Hindi or Odia.
"""
from __future__ import annotations

import difflib
import ipaddress
import re
from dataclasses import dataclass, field
from importlib import resources
from urllib.parse import parse_qs, unquote, urlparse

PAYLOAD_CAP = 80


def _load(name: str) -> list[str]:
    text = resources.files("qrkavach.data").joinpath(name).read_text(encoding="utf-8")
    return [ln.strip().lower() for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]


KNOWN_HANDLES = set(_load("known_handles.txt"))
ORG_WORDS = _load("org_words.txt")
RECEIVE_WORDS = _load("receive_words.txt")
BANK_DOMAINS = _load("bank_domains.txt")
SHORTENERS = set(_load("shorteners.txt"))
BRAND_TOKENS = ["sbi", "onlinesbi", "hdfc", "icici", "axis", "kotak", "pnb", "rbi", "npci",
                "paytm", "phonepe", "gpay", "uidai", "incometax", "yono", "bhim"]

PHONE_RE = re.compile(r"^(\+?91)?[6-9]\d{9}$")


@dataclass
class Reason:
    rule: str
    points: int
    key: str
    params: dict = field(default_factory=dict)


@dataclass
class PayloadResult:
    kind: str
    text: str
    fields: dict
    score: int
    reasons: list[Reason]
    force_amber: bool = False


def classify(text: str) -> str:
    t = text.strip().lower()
    if t.startswith("upi://pay"):
        return "upi"
    if t.startswith("upi://mandate"):
        return "upi_mandate"
    if t.startswith(("http://", "https://", "www.")):
        return "url"
    if t.startswith(("sms:", "smsto:", "mmsto:")):
        return "sms"
    if t.startswith("tel:"):
        return "tel"
    if t.startswith("intent:") or t.startswith("intent://"):
        return "intent"
    if t.startswith("wifi:"):
        return "wifi"
    return "text"


def _has_word(text: str, words: list[str]) -> str | None:
    """Return the first word found as a whole word (or phrase) in text."""
    low = text.lower()
    for w in words:
        if w.isascii():
            if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", low):
                return w
        elif w in low:
            return w
    return None


def _alnum(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def parse_upi(text: str) -> dict:
    q = parse_qs(urlparse(text.strip()).query, keep_blank_values=True)
    return {k.lower(): unquote(v[0]).strip() for k, v in q.items()}


def check_upi(text: str) -> PayloadResult:
    f = parse_upi(text)
    pa, pn, am, tn = f.get("pa", ""), f.get("pn", ""), f.get("am", ""), f.get("tn", "")
    local, _, handle = pa.partition("@")
    handle = handle.lower()
    reasons: list[Reason] = []

    # R1: payee name claims an organisation but the UPI ID looks personal.
    org = _has_word(pn, ORG_WORDS)
    if org:
        is_phone = bool(PHONE_RE.match(local))
        similarity = difflib.SequenceMatcher(None, _alnum(pn), _alnum(local)).ratio()
        if is_phone or similarity < 0.4:
            reasons.append(Reason("R1", 35, "r1_phone" if is_phone else "r1_mismatch",
                                  {"pn": pn, "pa": pa}))

    # R2: note or name promises money to the scanner.
    word = _has_word(f"{tn} {pn}", RECEIVE_WORDS)
    if word:
        reasons.append(Reason("R2", 30, "r2", {"word": word}))

    # R3: amount already filled in.
    if am:
        pts = 15 if reasons else 5
        reasons.append(Reason("R3", pts, "r3", {"am": am}))

    # R4: bank handle not in the known list.
    if handle and handle not in KNOWN_HANDLES:
        reasons.append(Reason("R4", 20, "r4", {"handle": handle}))
    if not pa:
        reasons.append(Reason("R4", 20, "r4_missing", {}))

    score = min(sum(r.points for r in reasons), PAYLOAD_CAP)
    return PayloadResult("upi", text, f, score, reasons)


def _lookalike(host: str) -> str | None:
    for d in BANK_DOMAINS:
        if host == d or host.endswith("." + d):
            return None
    tokens = set(re.split(r"[.\-_]", host))
    for b in BRAND_TOKENS:
        if b in tokens or (len(b) >= 4 and b in host):
            return b
    base = host.split(":")[0]
    for d in BANK_DOMAINS:
        if difflib.SequenceMatcher(None, base, d).ratio() >= 0.8:
            return d
    return None


def check_url(text: str) -> PayloadResult:
    raw = text.strip()
    u = urlparse(raw if "://" in raw else "http://" + raw)
    host = (u.hostname or "").lower()
    reasons: list[Reason] = []
    if u.scheme == "http":
        reasons.append(Reason("R5", 15, "url_http", {}))
    if host in SHORTENERS:
        reasons.append(Reason("R5", 30, "url_short", {"host": host}))
    try:
        ipaddress.ip_address(host)
        reasons.append(Reason("R5", 30, "url_ip", {"host": host}))
    except ValueError:
        pass
    if "xn--" in host:
        reasons.append(Reason("R5", 30, "url_puny", {"host": host}))
    brand = _lookalike(host)
    if brand:
        reasons.append(Reason("R5", 40, "url_lookalike", {"host": host, "brand": brand}))
    score = min(sum(r.points for r in reasons), PAYLOAD_CAP)
    return PayloadResult("url", raw, {"host": host, "scheme": u.scheme}, score, reasons)


def check_payload(text: str) -> PayloadResult:
    kind = classify(text)
    if kind == "upi":
        return check_upi(text)
    if kind == "url":
        return check_url(text)
    if kind in ("sms", "tel", "intent", "upi_mandate"):
        r = Reason("R5", 40, f"kind_{kind}", {})
        return PayloadResult(kind, text, {}, 40, [r], force_amber=True)
    if kind == "text":
        word = _has_word(text, RECEIVE_WORDS)
        if word:
            r = Reason("R2", 30, "r2", {"word": word})
            return PayloadResult(kind, text, {}, 30, [r])
    return PayloadResult(kind, text, {}, 0, [])
