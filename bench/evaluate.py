"""Run QR-Kavach and two baselines on UPI-QR-Scam-Bench and print the tables.

python bench/evaluate.py --data bench/upi-qr-scam-bench-v1 [--md results.md]
A QR counts as flagged when the verdict is Amber or Red.
"""
from __future__ import annotations

import argparse
import csv
import time
from collections import defaultdict
from pathlib import Path

from qrkavach import analyze_file
from qrkavach.image import decode, load_image
from qrkavach.rules import RECEIVE_WORDS, _has_word, check_url, classify


def url_only(texts: list[str]) -> bool:
    """Earlier work: only links are checked."""
    return any(classify(t) == "url" and check_url(t).score >= 30 for t in texts)


def keyword_only(texts: list[str]) -> bool:
    from urllib.parse import unquote
    return any(_has_word(unquote(t), RECEIVE_WORDS) for t in texts)


def metrics(pairs):
    tp = sum(1 for y, p in pairs if y and p)
    fp = sum(1 for y, p in pairs if not y and p)
    fn = sum(1 for y, p in pairs if y and not p)
    tn = sum(1 for y, p in pairs if not y and not p)
    acc = (tp + tn) / len(pairs)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, acc=acc, prec=prec, rec=rec, f1=f1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="bench/upi-qr-scam-bench-v1")
    ap.add_argument("--md", help="also write the tables as Markdown to this file")
    a = ap.parse_args()
    root = Path(a.data)
    rows = list(csv.DictReader(open(root / "labels.csv", encoding="utf-8")))

    systems = {"QR-Kavach v1.1 (+ finder check)": [], "QR-Kavach v1.0 (as in report)": [], "URL-only baseline": [], "Keyword-only baseline": []}
    by_group = defaultdict(lambda: defaultdict(int))
    group_n = defaultdict(int)
    decoded_ok, both_found, sticker_n, times, misses = 0, 0, 0, [], []
    for r in rows:
        path = str(root / "images" / r["file"])
        y = r["label"] == "scam"
        t0 = time.perf_counter()
        res = analyze_file(path)
        times.append((time.perf_counter() - t0) * 1000)
        res10 = analyze_file(path, finder_check=False)
        texts = [c.text for c in res.codes]
        preds = {"QR-Kavach v1.1 (+ finder check)": res.flagged,
                 "QR-Kavach v1.0 (as in report)": res10.flagged,
                 "URL-only baseline": url_only(texts),
                 "Keyword-only baseline": keyword_only(texts)}
        if r["in_main_set"] == "1":
            decoded_ok += bool(res.codes)
            for k, p in preds.items():
                systems[k].append((y, p))
        if r["group"] == "sticker_over_qr":
            sticker_n += 1
            both_found += len(decode(load_image(path))) >= 2
        if y:
            group_n[r["group"]] += 1
            for k, p in preds.items():
                by_group[r["group"]][k] += p
            if not res.flagged:
                misses.append((r["file"], res.score, res.verdict))

    out = []
    out.append("## Detection on the 100-QR main set (flagged = Amber or Red)\n")
    out.append("| System | Accuracy | Precision | Recall | F1 |\n|---|---:|---:|---:|---:|")
    for k, pairs in systems.items():
        m = metrics(pairs)
        out.append(f"| {k} | {m['acc']:.1%} | {m['prec']:.1%} | {m['rec']:.1%} | {m['f1']:.1%} |")
    m = metrics(systems["QR-Kavach v1.1 (+ finder check)"])
    out.append(f"\nConfusion matrix (QR-Kavach v1.1): TP={m['tp']} FN={m['fn']} FP={m['fp']} TN={m['tn']}\n")
    out.append("## Scams flagged by group\n")
    out.append("| Scam group | Count | v1.1 | v1.0 | URL-only | Keyword-only |\n|---|---:|---:|---:|---:|---:|")
    for g, n in group_n.items():
        row = by_group[g]
        out.append(f"| {g}{' (extra)' if g == 'evasive' else ''} | {n} | "
                   + " | ".join(str(row[k]) for k in systems) + " |")
    out.append(f"\nDecoded: {decoded_ok} of {sum(r['in_main_set'] == '1' for r in rows)} main-set images. "
               f"Sticker images with both codes found: {both_found} of {sticker_n}. "
               f"Mean time per image: {sum(times) / len(times):.1f} ms.\n")
    out.append("Missed scams: " + ", ".join(f"{f} ({v} {s})" for f, s, v in misses))
    text = "\n".join(out)
    print(text)
    if a.md:
        Path(a.md).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
