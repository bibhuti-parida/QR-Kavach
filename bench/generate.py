"""Generate UPI-QR-Scam-Bench v1: 100 labelled QR images + 5 evasive extras.

Synthetic by design (no public set of real UPI scam QRs exists). Fixed seed, so
anyone can rebuild the identical set:  python bench/generate.py --out bench/upi-qr-scam-bench-v1
"""
from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path
from urllib.parse import quote

import qrcode
from PIL import Image, ImageDraw

SEED = 2025

FIRST = ["Ramesh", "Suresh", "Priya", "Anita", "Rakesh", "Sunita", "Manoj", "Kavita", "Ajay",
         "Pooja", "Bikash", "Sasmita", "Debasis", "Lipika", "Prakash", "Rashmi", "Sanjay", "Mamata",
         "Amit", "Neha", "Subrat", "Jyoti", "Ashok", "Smita", "Rajesh", "Gita", "Manas", "Archana"]
SHOP = ["Kirana Store", "Medical", "General Store", "Tea Stall", "Sweets", "Mobile Shop",
        "Tiffin Centre", "Fruits", "Stationery", "Hardware", "Bakery", "Tailors"]
GOOD_HANDLES = ["okaxis", "okhdfcbank", "oksbi", "okicici", "ybl", "ibl", "paytm", "axl", "upi",
                "apl", "sbi", "kotak", "ptyes"]
BAD_HANDLES = ["okaxiss", "ybll", "paytmm", "oksbii", "upii", "okhdfc", "phonpe", "sbipay"]
REAL_URLS = ["https://onlinesbi.sbi/", "https://www.hdfcbank.com/", "https://www.icicibank.com/",
             "https://www.vssut.ac.in/", "https://www.india.gov.in/", "https://www.npci.org.in/",
             "https://cybercrime.gov.in/", "https://uidai.gov.in/", "https://www.irctc.co.in/",
             "https://www.incometax.gov.in/"]
BAD_URLS = ["https://bit.ly/3kYcRef", "http://103.21.58.144/upi/verify",
            "https://sbi-kyc-update.in/login", "https://hdfcbank-reward.com/claim",
            "https://xn--pytm-9qa.com/cashback", "https://tinyurl.com/refund-npci"]


def upi(pa, pn, am=None, tn=None):
    s = f"upi://pay?pa={pa}&pn={quote(pn)}"
    if am:
        s += f"&am={am}&cu=INR"
    if tn:
        s += f"&tn={quote(tn)}"
    return s


def qr_img(text: str, box: int = 8) -> Image.Image:
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=box, border=4)
    q.add_data(text)
    q.make(fit=True)
    return q.make_image(fill_color="black", back_color="white").convert("RGB")


def on_card(img: Image.Image, rng: random.Random) -> Image.Image:
    """Place the QR on a coloured shop-standee card so images are not all identical."""
    pad = rng.randint(30, 60)
    tone = rng.choice([(255, 236, 179), (200, 230, 255), (255, 255, 255), (225, 245, 220)])
    card = Image.new("RGB", (img.width + 2 * pad, img.height + 2 * pad + 40), tone)
    card.paste(img, (pad, pad + 40))
    ImageDraw.Draw(card).rectangle([pad, 8, card.width - pad, 30], fill=(40, 40, 40))
    return card


def sticker(genuine: str, fake: str, rng: random.Random) -> Image.Image:
    """Genuine QR with a scammer's QR sticker pasted over part of it."""
    base = on_card(qr_img(genuine), rng)
    stk = qr_img(fake, box=rng.choice([6, 7, 8]))
    overlap = rng.uniform(0.0, 0.55)  # share of the original's width the sticker covers
    x0 = int(base.width * (1 - overlap) - stk.width * 0.15)
    y0 = int(base.height * rng.uniform(0.1, 0.3))
    canvas = Image.new("RGB", (max(base.width, x0 + stk.width) + 20,
                               max(base.height, y0 + stk.height) + 20), (245, 245, 245))
    canvas.paste(base, (0, 0))
    canvas.paste(stk, (x0, y0))
    return canvas


def build(rng: random.Random) -> list[dict]:
    rows: list[dict] = []
    person = lambda: rng.choice(FIRST)
    phone = lambda: str(rng.choice([6, 7, 8, 9])) + "".join(str(rng.randint(0, 9)) for _ in range(9))

    def add(group, label, text, img=None, extra=False):
        rows.append({"group": group, "label": label, "payload": text, "img": img, "extra": extra})

    for _ in range(30):  # personal and shop UPI
        n = person()
        name = n + (" " + rng.choice(SHOP) if rng.random() < 0.6 else " Kumar")
        pa = name.lower().replace(" ", "")[:14] + rng.choice(["", str(rng.randint(1, 99))])
        add("personal_shop_upi", "genuine", upi(f"{pa}@{rng.choice(GOOD_HANDLES)}", name))
    for _ in range(10):  # shop bill with amount
        name = person() + " " + rng.choice(SHOP)
        pa = name.lower().replace(" ", "")[:14]
        add("shop_bill_upi", "genuine", upi(f"{pa}@{rng.choice(GOOD_HANDLES)}", name,
                                           am=str(rng.randint(40, 2500)),
                                           tn=rng.choice(["Bill", "Order", "Groceries", "Medicine"])))
    for u in REAL_URLS:
        add("real_url", "genuine", u)

    notes = ["Refund of order", "Cashback receive", "KYC refund", "Prize money", "Lottery winner",
             "Reward points", "Paise milenge", "Inaam jeeta", "Paisa wapas", "Claim your bonus"]
    for i in range(20):  # refund / prize
        n = person()
        am = str(rng.choice([499, 999, 1999, 2500, 4999, 5000, 9999])) if i % 4 else None
        add("refund_prize_upi", "scam", upi(f"{n.lower()}{rng.randint(10, 999)}@{rng.choice(GOOD_HANDLES)}",
                                           n, am=am, tn=rng.choice(notes)))
    orgs = ["SBI Refund", "Paytm Cashback", "HDFC Customer Care", "RBI Office", "Govt Subsidy Cell",
            "ICICI Bank Helpdesk", "PhonePe Support", "Amazon Refund Desk", "Electricity Office",
            "LIC Office", "Axis Bank", "Cyber Cell"]
    for o in orgs:  # organisation name on a phone-number ID
        add("org_name_mismatch", "scam", upi(f"{phone()}@{rng.choice(GOOD_HANDLES)}", o,
                                            am=str(rng.choice([1, 10, 2999])) if rng.random() < 0.5 else None))
    for h in BAD_HANDLES[:6]:  # unknown handle
        n = person()
        add("unknown_handle", "scam", upi(f"{n.lower()}{rng.randint(1, 99)}@{h}", n,
                                         am=str(rng.randint(100, 3000)) if rng.random() < 0.5 else None))
    for u in BAD_URLS:
        add("malicious_url", "scam", u)
    for _ in range(6):  # sticker over a genuine shop QR
        shop = person() + " " + rng.choice(SHOP)
        genuine = upi(shop.lower().replace(" ", "")[:14] + "@" + rng.choice(GOOD_HANDLES), shop)
        fake = upi(f"{person().lower()}{rng.randint(10, 99)}@{rng.choice(GOOD_HANDLES)}", shop)
        add("sticker_over_qr", "scam", fake, img=sticker(genuine, fake, rng))
    for _ in range(5):  # evasive: everything looks normal
        n = person() + " " + rng.choice(SHOP)
        add("evasive", "scam", upi(n.lower().replace(" ", "")[:14] + "@" + rng.choice(GOOD_HANDLES), n),
            extra=True)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="bench/upi-qr-scam-bench-v1")
    out = Path(ap.parse_args().out)
    (out / "images").mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    rows = build(rng)
    with open(out / "labels.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "label", "group", "in_main_set", "payload"])
        for i, r in enumerate(rows, 1):
            name = f"{'x' if r['extra'] else 'q'}{i:03d}_{r['group']}.png"
            (r["img"] or on_card(qr_img(r["payload"]), rng)).save(out / "images" / name)
            w.writerow([name, r["label"], r["group"], int(not r["extra"]), r["payload"]])
    main_n = sum(not r["extra"] for r in rows)
    print(f"wrote {len(rows)} images ({main_n} main + {len(rows) - main_n} extra) to {out}")


if __name__ == "__main__":
    main()
