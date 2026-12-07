"""Command line: qrkavach scan IMAGE... | qrkavach text PAYLOAD"""
from __future__ import annotations

import argparse
import json
import sys

from .scorer import analyze_file, analyze_text

COLOURS = {"green": "\033[42;30m", "amber": "\033[43;30m", "red": "\033[41;97m", "none": "\033[47;30m"}


def show(name: str, res, lang: str, as_json: bool) -> None:
    if as_json:
        print(json.dumps({"input": name, **res.to_dict(lang)}, ensure_ascii=False))
        return
    tty = sys.stdout.isatty()
    tag = f" {res.verdict.upper()} {res.score}/100 "
    print(f"{name}\n  {COLOURS[res.verdict] + tag + chr(27) + '[0m' if tty else tag}  {res.headline(lang)}")
    if res.direction(lang):
        print("  " + res.direction(lang))
    for line in res.explain(lang):
        print("    " + line)
    if res.verdict == "red":
        from .messages import t
        print("  " + t("next_step", lang))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="qrkavach", description="Check a QR code before you pay.")
    p.add_argument("--lang", choices=["en", "hi", "or"], default="en", help="message language")
    p.add_argument("--json", action="store_true", help="print one JSON object per input")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="scan image files")
    s.add_argument("images", nargs="+")
    tx = sub.add_parser("text", help="score a decoded payload string")
    tx.add_argument("payload")
    a = p.parse_args(argv)
    worst = 0
    if a.cmd == "scan":
        for path in a.images:
            r = analyze_file(path)
            show(path, r, a.lang, a.json)
            worst = max(worst, {"green": 0, "none": 0, "amber": 1, "red": 2}[r.verdict])
    else:
        r = analyze_text(a.payload)
        show("payload", r, a.lang, a.json)
        worst = {"green": 0, "none": 0, "amber": 1, "red": 2}[r.verdict]
    return worst  # exit code: 0 green, 1 amber, 2 red


if __name__ == "__main__":
    raise SystemExit(main())
