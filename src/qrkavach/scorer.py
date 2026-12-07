"""Combine the payload layer (max 80) and structure layer (max 20) into one verdict."""
from __future__ import annotations

from dataclasses import dataclass, field

from .messages import t
from .rules import PayloadResult, Reason, check_payload

AMBER_AT = 30
RED_AT = 60


@dataclass
class Result:
    verdict: str  # green | amber | red | none
    score: int
    payload_score: int
    structure_score: int
    codes: list[PayloadResult]
    reasons: list[Reason] = field(default_factory=list)

    @property
    def flagged(self) -> bool:
        return self.verdict in ("amber", "red")

    def headline(self, lang: str = "en") -> str:
        return t("no_qr", lang) if self.verdict == "none" else t(f"verdict_{self.verdict}", lang)

    def direction(self, lang: str = "en") -> str:
        """The plain 'which way does the money go' line."""
        if not self.codes:
            return ""
        c = self.codes[0]
        if c.kind == "upi":
            pa = c.fields.get("pa", "?")
            am = c.fields.get("am")
            line = t("send_amount", lang, am=fmt_inr(am), pa=pa) if am else t("send_open", lang, pa=pa)
            if self.verdict == "green" and c.fields.get("pn"):
                line = t("paying", lang, pn=c.fields["pn"]) + " " + line
            return line
        if c.kind == "url":
            return t("opens_url", lang, host=c.fields.get("host", ""))
        return ""

    def explain(self, lang: str = "en") -> list[str]:
        return [f"+{r.points}  {t(r.key, lang, **r.params)}" for r in self.reasons]

    def to_dict(self, lang: str = "en") -> dict:
        return {
            "verdict": self.verdict, "score": self.score,
            "payload_score": self.payload_score, "structure_score": self.structure_score,
            "headline": self.headline(lang), "direction": self.direction(lang),
            "reasons": [{"rule": r.rule, "points": r.points, "text": t(r.key, lang, **r.params)}
                        for r in self.reasons],
            "next_step": t("next_step", lang) if self.verdict == "red" else None,
            "codes": [{"kind": c.kind, "text": c.text, "fields": c.fields} for c in self.codes],
        }


def fmt_inr(am: str) -> str:
    """4999 -> 4,999 ; 125000 -> 1,25,000 (Indian digit grouping)."""
    try:
        whole, _, paise = f"{float(am):.2f}".partition(".")
    except ValueError:
        return am
    head, tail = whole[:-3], whole[-3:]
    while len(head) > 2:
        tail = head[-2:] + "," + tail
        head = head[:-2]
    out = (head + "," + tail) if head else tail
    return out if paise == "00" else f"{out}.{paise}"


def band(score: int) -> str:
    return "red" if score >= RED_AT else "amber" if score >= AMBER_AT else "green"


def combine(payloads: list[PayloadResult], structure: int = 0,
            structure_reasons: list[Reason] | None = None, tamper: bool = False) -> Result:
    if not payloads:
        return Result("none", 0, 0, 0, [])
    payloads = sorted(payloads, key=lambda p: p.score, reverse=True)
    worst = payloads[0]
    total = worst.score + structure
    verdict = band(total)
    if (tamper or any(p.force_amber for p in payloads)) and verdict == "green":
        verdict = "amber"  # hard override: never Green
    reasons = list(worst.reasons) + list(structure_reasons or [])
    return Result(verdict, total, worst.score, structure, payloads, reasons)


def analyze_text(text: str) -> Result:
    """Score a decoded payload string (no image, so no structure layer)."""
    return combine([check_payload(text)])


def analyze_image(img, finder_check: bool = True) -> Result:
    """finder_check=False reproduces the v1.0 method described in the project report."""
    from .image import decode, measure, stray_finders, structure_score
    codes = decode(img)
    payloads = [check_payload(c.text) for c in codes]
    structs = [measure(img, c) for c in codes]
    stray = stray_finders(img, codes) if finder_check and codes else 0
    s_score, s_reasons, tamper = structure_score(structs, len(codes), stray)
    return combine(payloads, s_score, s_reasons, tamper)


def analyze_file(path: str, finder_check: bool = True) -> Result:
    from .image import load_image
    return analyze_image(load_image(path), finder_check)
