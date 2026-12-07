"""User-facing text in English, Hindi and Odia.

Hindi and Odia strings were written for this project and should be checked by a
native speaker before a public release. Keep {placeholders} unchanged.
"""
from __future__ import annotations

LANGS = ("en", "hi", "or")

M: dict[str, dict[str, str]] = {
    "verdict_green": {"en": "Looks normal", "hi": "सामान्य लगता है", "or": "ସାଧାରଣ ଲାଗୁଛି"},
    "verdict_amber": {"en": "Be careful", "hi": "सावधान रहें", "or": "ସାବଧାନ ରୁହନ୍ତୁ"},
    "verdict_red": {"en": "Likely scam", "hi": "धोखाधड़ी की आशंका", "or": "ଠକେଇ ହେବାର ସମ୍ଭାବନା"},
    "send_amount": {
        "en": "This QR will SEND ₹{am} from your account to {pa}. It cannot give you money.",
        "hi": "यह QR आपके खाते से ₹{am} {pa} को भेजेगा। यह आपको पैसे नहीं दे सकता।",
        "or": "ଏହି QR ଆପଣଙ୍କ ଖାତାରୁ ₹{am} {pa} କୁ ପଠାଇବ। ଏହା ଆପଣଙ୍କୁ ଟଙ୍କା ଦେଇପାରିବ ନାହିଁ।",
    },
    "send_open": {
        "en": "Scanning this lets you SEND money to {pa}. A QR can never give you money.",
        "hi": "इसे स्कैन करके आप {pa} को पैसे भेजेंगे। कोई भी QR आपको पैसे नहीं दे सकता।",
        "or": "ଏହାକୁ ସ୍କାନ କଲେ ଆପଣ {pa} କୁ ଟଙ୍କା ପଠାଇବେ। କୌଣସି QR ଆପଣଙ୍କୁ ଟଙ୍କା ଦେଇପାରିବ ନାହିଁ।",
    },
    "paying": {"en": "You are paying {pn}.", "hi": "आप {pn} को भुगतान कर रहे हैं।",
               "or": "ଆପଣ {pn} କୁ ପେମେଣ୍ଟ କରୁଛନ୍ତି।"},
    "opens_url": {"en": "This QR opens a website: {host}", "hi": "यह QR एक वेबसाइट खोलता है: {host}",
                  "or": "ଏହି QR ଏକ ୱେବସାଇଟ୍ ଖୋଲେ: {host}"},
    "next_step": {
        "en": "Do not enter your UPI PIN. If money was taken, call 1930 at once or report at cybercrime.gov.in.",
        "hi": "अपना UPI PIN न डालें। पैसे कट गए हों तो तुरंत 1930 पर कॉल करें या cybercrime.gov.in पर शिकायत करें।",
        "or": "ଆପଣଙ୍କ UPI PIN ଦିଅନ୍ତୁ ନାହିଁ। ଟଙ୍କା କଟିଯାଇଥିଲେ ତୁରନ୍ତ 1930 କୁ କଲ୍ କରନ୍ତୁ କିମ୍ବା cybercrime.gov.in ରେ ଅଭିଯୋଗ କରନ୍ତୁ।",
    },
    "no_qr": {"en": "No QR code found. Try a sharper, closer photo.",
              "hi": "कोई QR कोड नहीं मिला। पास से साफ़ फ़ोटो लें।",
              "or": "କୌଣସି QR କୋଡ୍ ମିଳିଲା ନାହିଁ। ପାଖରୁ ସ୍ପଷ୍ଟ ଫଟୋ ନିଅନ୍ତୁ।"},
    # Reasons
    "r1_phone": {
        "en": "Name '{pn}' claims to be an organisation, but the UPI ID is a personal phone number.",
        "hi": "नाम '{pn}' किसी संस्था का होने का दावा करता है, पर UPI ID एक निजी फ़ोन नंबर है।",
        "or": "ନାମ '{pn}' ଏକ ସଂସ୍ଥାର ବୋଲି ଦାବି କରୁଛି, କିନ୍ତୁ UPI ID ଏକ ବ୍ୟକ୍ତିଗତ ଫୋନ୍ ନମ୍ବର।",
    },
    "r1_mismatch": {
        "en": "Name '{pn}' claims to be an organisation, but the UPI ID '{pa}' does not match it.",
        "hi": "नाम '{pn}' किसी संस्था का होने का दावा करता है, पर UPI ID '{pa}' उससे मेल नहीं खाती।",
        "or": "ନାମ '{pn}' ଏକ ସଂସ୍ଥାର ବୋଲି ଦାବି କରୁଛି, କିନ୍ତୁ UPI ID '{pa}' ତା ସହ ମେଳ ଖାଉନାହିଁ।",
    },
    "r2": {
        "en": "Promises money to you ('{word}'). A UPI QR can only SEND money.",
        "hi": "आपको पैसे मिलने का वादा करता है ('{word}')। UPI QR से पैसे सिर्फ़ भेजे जाते हैं।",
        "or": "ଆପଣଙ୍କୁ ଟଙ୍କା ମିଳିବାର ପ୍ରତିଶ୍ରୁତି ଦେଉଛି ('{word}')। UPI QR ରେ କେବଳ ଟଙ୍କା ପଠାଯାଏ।",
    },
    "r3": {"en": "Amount is already filled in (₹{am}).", "hi": "राशि पहले से भरी हुई है (₹{am})।",
           "or": "ରାଶି ପୂର୍ବରୁ ଭରାଯାଇଛି (₹{am})।"},
    "r4": {"en": "Unknown bank handle '@{handle}'.", "hi": "अनजान बैंक हैंडल '@{handle}'।",
           "or": "ଅଜଣା ବ୍ୟାଙ୍କ ହ୍ୟାଣ୍ଡଲ୍ '@{handle}'।"},
    "r4_missing": {"en": "No payee UPI ID in the code.", "hi": "कोड में प्राप्तकर्ता की UPI ID नहीं है।",
                   "or": "କୋଡ୍ ରେ ପ୍ରାପକଙ୍କ UPI ID ନାହିଁ।"},
    "url_http": {"en": "Website is not encrypted (http).", "hi": "वेबसाइट सुरक्षित नहीं है (http)।",
                 "or": "ୱେବସାଇଟ୍ ସୁରକ୍ଷିତ ନୁହେଁ (http)।"},
    "url_short": {"en": "Link is hidden behind a shortener ({host}).",
                  "hi": "लिंक शॉर्टनर के पीछे छिपा है ({host})।",
                  "or": "ଲିଙ୍କ୍ ଏକ ଶର୍ଟନର ପଛରେ ଲୁଚିଛି ({host})।"},
    "url_ip": {"en": "Link points to a bare IP address ({host}).",
               "hi": "लिंक सीधे एक IP पते पर जाता है ({host})।",
               "or": "ଲିଙ୍କ୍ ସିଧା ଏକ IP ଠିକଣାକୁ ଯାଏ ({host})।"},
    "url_puny": {"en": "Link uses look-alike letters (punycode).",
                 "hi": "लिंक में मिलते-जुलते अक्षर हैं (punycode)।",
                 "or": "ଲିଙ୍କ୍ ରେ ସମାନ ଦେଖାଯାଉଥିବା ଅକ୍ଷର ଅଛି (punycode)।"},
    "url_lookalike": {"en": "'{host}' imitates a bank or payment site ({brand}) but is not official.",
                      "hi": "'{host}' किसी बैंक/पेमेंट साइट ({brand}) की नकल है, आधिकारिक नहीं।",
                      "or": "'{host}' ଏକ ବ୍ୟାଙ୍କ/ପେମେଣ୍ଟ ସାଇଟ୍ ({brand}) ର ନକଲ, ସରକାରୀ ନୁହେଁ।"},
    "kind_sms": {"en": "QR sends an SMS from your phone.", "hi": "यह QR आपके फ़ोन से SMS भेजता है।",
                 "or": "ଏହି QR ଆପଣଙ୍କ ଫୋନ୍ ରୁ SMS ପଠାଏ।"},
    "kind_tel": {"en": "QR dials a phone number.", "hi": "यह QR एक फ़ोन नंबर डायल करता है।",
                 "or": "ଏହି QR ଏକ ଫୋନ୍ ନମ୍ବର ଡାଏଲ୍ କରେ।"},
    "kind_intent": {"en": "QR launches an app directly (Android intent).",
                    "hi": "यह QR सीधे कोई ऐप खोलता है (Android intent)।",
                    "or": "ଏହି QR ସିଧା ଏକ ଆପ୍ ଖୋଲେ (Android intent)।"},
    "kind_upi_mandate": {"en": "QR sets up a recurring UPI AutoPay mandate.",
                         "hi": "यह QR बार-बार कटने वाला UPI AutoPay मैंडेट बनाता है।",
                         "or": "ଏହି QR ବାରମ୍ବାର କଟୁଥିବା UPI AutoPay ମ୍ୟାଣ୍ଡେଟ୍ ତିଆରି କରେ।"},
    "s_version": {"en": "Unusually large QR (version {v}).", "hi": "असामान्य रूप से बड़ा QR (version {v})।",
                  "or": "ଅସାଧାରଣ ବଡ଼ QR (version {v})।"},
    "s_length": {"en": "Very long hidden text ({n} characters).", "hi": "बहुत लंबा छिपा टेक्स्ट ({n} अक्षर)।",
                 "or": "ବହୁତ ଲମ୍ବା ଲୁଚିଥିବା ଲେଖା ({n} ଅକ୍ଷର)।"},
    "s_dark": {"en": "Odd dark-module ratio ({r}).", "hi": "काले मॉड्यूल का असामान्य अनुपात ({r})।",
               "or": "କଳା ମଡ୍ୟୁଲ୍ ର ଅସାଧାରଣ ଅନୁପାତ ({r})।"},
    "s_quiet": {"en": "No white border around the code (possibly pasted on).",
                "hi": "कोड के चारों ओर सफ़ेद किनारा नहीं (शायद ऊपर चिपकाया गया)।",
                "or": "କୋଡ୍ ଚାରିପଟେ ଧଳା ଧାର ନାହିଁ (ହୁଏତ ଉପରେ ଲଗାଯାଇଛି)।"},
    "tamper": {"en": "{n} QR codes in one picture: a sticker may be pasted over the real one.",
               "hi": "एक ही तस्वीर में {n} QR कोड: असली QR पर स्टिकर चिपका हो सकता है।",
               "or": "ଗୋଟିଏ ଛବିରେ {n}ଟି QR କୋଡ୍: ଅସଲି QR ଉପରେ ଷ୍ଟିକର୍ ଲଗାଯାଇଥାଇପାରେ।"},
    "tamper_partial": {
        "en": "Corner marks of another QR are visible around this one: a sticker may be hiding the real code.",
        "hi": "इस QR के आसपास किसी दूसरे QR के कोने दिख रहे हैं: स्टिकर असली कोड को छिपा रहा हो सकता है।",
        "or": "ଏହି QR ଚାରିପଟେ ଆଉ ଏକ QR ର କୋଣ ଦେଖାଯାଉଛି: ଷ୍ଟିକର୍ ଅସଲି କୋଡ୍ କୁ ଲୁଚାଇଥାଇପାରେ।",
    },
}


def t(key: str, lang: str = "en", **params) -> str:
    entry = M[key]
    return entry.get(lang, entry["en"]).format(**params)
