# QR-Kavach

[![tests](https://github.com/bibhuti-parida/QR-Kavach/actions/workflows/tests.yml/badge.svg)](https://github.com/bibhuti-parida/QR-Kavach/actions/workflows/tests.yml)

**Check a QR code before you pay.** QR-Kavach reads what a UPI QR code will
actually do and says it in plain words, in English, Hindi or Odia:

```
$ qrkavach text "upi://pay?pa=9876543210@ybl&pn=SBI%20Refund%20Desk&am=4999&tn=KYC%20refund%20receive"
 RED 80/100   Likely scam
  This QR will SEND ₹4,999 from your account to 9876543210@ybl. It cannot give you money.
    +35  Name 'SBI Refund Desk' claims to be an organisation, but the UPI ID is a personal phone number.
    +30  Promises money to you ('refund'). A UPI QR can only SEND money.
    +15  Amount is already filled in (₹4,999).
  Do not enter your UPI PIN. If money was taken, call 1930 at once or report at cybercrime.gov.in.
```

Earlier QR phishing ("quishing") detectors look at links or at the QR image.
They cannot see the most common Indian QR fraud, "scan this to *receive* your
refund", because a UPI payment QR holds no link, only a payment instruction.
QR-Kavach decodes that instruction and scores it with rules anyone can read.
It needs no training data and runs offline.

## How it scores

Two layers add up to a score out of 100: **0–29 Green, 30–59 Amber, 60+ Red.**

**Payload layer (max 80)**

| Rule | Fires when | Points |
|---|---|---:|
| R1 Name / ID mismatch | payee name claims an organisation (bank, SBI, refund, customer care, govt…) and the UPI ID is a phone number or does not resemble the name | 35 |
| R2 Receive-money words | note or name says refund, cashback, prize, lottery, KYC, *paise milenge*, *inaam*, रिफंड, ଫେରସ୍ତ … | 30 |
| R3 Pre-filled amount | amount is set (5 alone, 15 when R1 or R2 also fired) | 5 / 15 |
| R4 Unknown handle | the part after `@` is not a known PSP or bank handle | 20 |
| R5 Non-UPI payload | link: plain http 15, shortener / IP / punycode 30, look-alike bank domain 40; `sms:`, `tel:`, `intent:`, UPI AutoPay mandate 40 and never Green | 15–40 |

**Structure layer (max 20)**: up to 5 for an unusual QR version, very long
payload, odd dark-module ratio or missing quiet zone; 15 for signs of a sticker:

- **T1** two or more readable QR codes in one picture (v1.0)
- **T2** two or more QR corner squares (finder patterns) that belong to no
  decoded code, so part of another QR is still visible under the sticker (new in v1.1)

Tampering, `sms:`, `tel:` and `intent:` payloads force at least Amber.
Every point comes with its reason in the output.

## Install and use

```bash
git clone https://github.com/bibhuti-parida/QR-Kavach.git && cd QR-Kavach
pip install -e .
qrkavach scan photo.jpg     # one or more images
qrkavach --lang or scan photo.jpg
qrkavach --json scan *.png  # one JSON object per image
qrkavach text "upi://pay?pa=...&pn=..."
```

Exit code is 0 for Green, 1 for Amber, 2 for Red, so it can sit in a script.

```python
from qrkavach import analyze_file
r = analyze_file("photo.jpg")
print(r.verdict, r.score, r.direction("hi"), r.explain("hi"))
```

Optional: `pip install -e ".[zbar]"` adds pyzbar as a fallback decoder (needs
the zbar system library).

## Results on UPI-QR-Scam-Bench v1

The set is in [`bench/upi-qr-scam-bench-v1`](bench/upi-qr-scam-bench-v1) with a
dataset card. 100 images, 50 genuine and 50 scam; flagged = Amber or Red.

| System | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| QR-Kavach v1.1 (+ finder check) | 94.0% | 100.0% | 88.0% | 93.6% |
| QR-Kavach v1.0 (as in the report) | 89.0% | 100.0% | 78.0% | 87.6% |
| URL-only baseline | 56.0% | 100.0% | 12.0% | 21.4% |
| Keyword-only baseline | 78.0% | 100.0% | 56.0% | 71.8% |

No genuine QR was flagged. Per group, QR-Kavach v1.1 caught all 20
refund/prize scams, 12/12 organisation-name scams, 6/6 malicious links and 6/6
stickers; it missed all 6 unknown-handle scams (20–26 points stays Green by
design) and all 5 evasive extras. Full tables: [`bench/RESULTS.md`](bench/RESULTS.md).

These numbers come from the set rebuilt by `bench/generate.py`. The run in the
project report used an earlier build of the set (91.0% accuracy, 90.1% F1 for v1.0).
**The data is synthetic and written by the same team that wrote the rules, so it
shows the rules work as designed, not how well they do against real scammers.**

## Limits

- Rules catch common patterns, not a scammer who makes every field look normal.
- Whether a UPI ID really belongs to the name shown needs a bank or NPCI lookup.
- The sticker checks need part of the original code to be visible.
- The finder check was tuned on clean generated images; busy real photos with
  other QR codes in view may trigger it.
- Hindi and Odia messages should be reviewed by native speakers.

## Project layout

```
src/qrkavach/   rules.py (payload layer)  image.py (decode + structure layer)
                scorer.py  messages.py (en/hi/or)  cli.py  data/*.txt (word lists)
bench/          generate.py  evaluate.py  RESULTS.md  upi-qr-scam-bench-v1/
tests/          pytest: one firing and one quiet case per rule, end-to-end images
web/            index.html: the browser demo (same rules in JavaScript)
```

Word lists in `src/qrkavach/data/` are plain text: add a handle, keyword or
bank domain there and the rules use it.

## Authors

Samira Jena and Bibhuti Kumar Parida, Department of Information Technology,
Veer Surendra Sai University of Technology, Burla. Supervised by Dr. Satyabrata Das.

References: Trad and Chehab, *Detecting Quishing Attacks with Machine Learning
Techniques Through QR Code Analysis*, arXiv:2505.03451 (2025); Akram, Sood and
Hassan, *QRïS: A Preemptive Novel Method for Quishing Detection Through
Structural Features of QR*, arXiv:2510.17175 (2025).

MIT licence (code), CC BY 4.0 (dataset).
