"""One test that fires and one that does not, per rule, plus the report's reference payloads."""
import pytest

from qrkavach import analyze_text, check_payload, classify
from qrkavach.scorer import band, fmt_inr

SCAM = "upi://pay?pa=9876543210@ybl&pn=SBI%20Refund%20Desk&am=4999&cu=INR&tn=KYC%20refund%20receive"


def keys(text):
    return {r.rule for r in check_payload(text).reasons}


@pytest.mark.parametrize("payload,score,verdict", [
    ("upi://pay?pa=rameshkirana@okaxis&pn=Ramesh%20Kirana%20Store", 0, "green"),
    ("upi://pay?pa=shop123@okhdfcbank&pn=Ganesh%20Medical&am=340", 5, "green"),
    (SCAM, 80, "red"),
])
def test_reference_payloads(payload, score, verdict):
    r = analyze_text(payload)
    assert (r.score, r.verdict) == (score, verdict)


def test_r1_fires_on_org_name_with_phone_id():
    assert "R1" in keys("upi://pay?pa=9123456789@ybl&pn=HDFC%20Customer%20Care")

def test_r1_fires_on_org_name_with_unrelated_id():
    assert "R1" in keys("upi://pay?pa=rahul.k99@oksbi&pn=SBI%20Helpdesk")

def test_r1_quiet_for_matching_org_id():
    assert "R1" not in keys("upi://pay?pa=hdfcbankcare@hdfcbank&pn=HDFC%20Bank%20Care")

def test_r1_quiet_for_person():
    assert "R1" not in keys("upi://pay?pa=9123456789@ybl&pn=Priya%20Das")

@pytest.mark.parametrize("tn", ["Cashback%20receive", "paise%20milenge", "inaam", "रिफंड", "ଫେରସ୍ତ"])
def test_r2_fires_in_english_hinglish_hindi_odia(tn):
    assert "R2" in keys(f"upi://pay?pa=a@ybl&pn=A&tn={tn}")

def test_r2_quiet_for_normal_note():
    assert "R2" not in keys("upi://pay?pa=a@ybl&pn=A&tn=Groceries")

def test_r2_whole_words_only():
    assert "R2" not in keys("upi://pay?pa=a@ybl&pn=A&tn=Unwonted")  # contains 'won'

def test_r3_points_depend_on_earlier_flags():
    alone = check_payload("upi://pay?pa=a@ybl&pn=A&am=10")
    assert [r.points for r in alone.reasons if r.rule == "R3"] == [5]
    paired = check_payload("upi://pay?pa=a@ybl&pn=A&am=10&tn=refund")
    assert [r.points for r in paired.reasons if r.rule == "R3"] == [15]

def test_r4_unknown_and_known_handle():
    assert "R4" in keys("upi://pay?pa=a@okaxiss&pn=A")
    assert "R4" not in keys("upi://pay?pa=a@okaxis&pn=A")

def test_payload_score_is_capped():
    r = check_payload("upi://pay?pa=9876543210@fakebank&pn=RBI%20Refund&am=1&tn=lottery")
    assert r.score == 80

@pytest.mark.parametrize("url,rule_key", [
    ("http://example.com", "url_http"),
    ("https://bit.ly/x", "url_short"),
    ("http://103.21.58.144/login", "url_ip"),
    ("https://xn--pytm-9qa.com", "url_puny"),
    ("https://sbi-kyc-update.in/login", "url_lookalike"),
])
def test_url_rules_fire(url, rule_key):
    assert rule_key in {r.key for r in check_payload(url).reasons}

@pytest.mark.parametrize("url", ["https://onlinesbi.sbi/", "https://www.hdfcbank.com/x", "https://www.vssut.ac.in"])
def test_official_urls_clean(url):
    assert check_payload(url).score == 0

@pytest.mark.parametrize("payload", ["sms:+919999999999?body=STOP", "tel:+919999999999",
                                     "intent://scan/#Intent;scheme=x;end", "upi://mandate?pa=a@ybl"])
def test_risky_kinds_never_green(payload):
    assert analyze_text(payload).verdict in ("amber", "red")

def test_classify():
    assert classify("UPI://PAY?pa=x@ybl") == "upi"
    assert classify("WIFI:S:home;;") == "wifi"
    assert classify("hello") == "text"

def test_bands():
    assert [band(s) for s in (0, 29, 30, 59, 60, 100)] == ["green"] * 2 + ["amber"] * 2 + ["red"] * 2

def test_indian_amount_format():
    assert fmt_inr("4999") == "4,999"
    assert fmt_inr("125000") == "1,25,000"
    assert fmt_inr("10.5") == "10.50"

@pytest.mark.parametrize("lang", ["en", "hi", "or"])
def test_messages_render_in_every_language(lang):
    d = analyze_text(SCAM).to_dict(lang)
    assert d["direction"] and d["next_step"] and len(d["reasons"]) == 3
    assert "4,999" in d["direction"]
