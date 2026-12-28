"""Deterministic Nepali text expansion before the playground pronunciation layer."""

import re
import unicodedata
from datetime import date

NUM = [
    "शून्य",
    "एक",
    "दुई",
    "तीन",
    "चार",
    "पाँच",
    "छ",
    "सात",
    "आठ",
    "नौ",
    "दस",
    "एघार",
    "बाह्र",
    "तेह्र",
    "चौध",
    "पन्ध्र",
    "सोह्र",
    "सत्र",
    "अठार",
    "उन्नाइस",
    "बीस",
    "एक्काइस",
    "बाइस",
    "तेइस",
    "चौबीस",
    "पच्चीस",
    "छब्बीस",
    "सत्ताइस",
    "अट्ठाइस",
    "उनन्तीस",
    "तीस",
    "एकतीस",
    "बत्तीस",
    "तेत्तीस",
    "चौँतीस",
    "पैँतीस",
    "छत्तीस",
    "सैँतीस",
    "अठतीस",
    "उनन्चालीस",
    "चालीस",
    "एकचालीस",
    "बयालीस",
    "त्रिचालीस",
    "चवालीस",
    "पैँतालीस",
    "छयालीस",
    "सतचालीस",
    "अठचालीस",
    "उनन्चास",
    "पचास",
    "एकाउन्न",
    "बाउन्न",
    "त्रिपन्न",
    "चौवन्न",
    "पचपन्न",
    "छपन्न",
    "सन्ताउन्न",
    "अन्ठाउन्न",
    "उनन्साठी",
    "साठी",
    "एकसट्ठी",
    "बयसट्ठी",
    "त्रिसट्ठी",
    "चौसट्ठी",
    "पैँसट्ठी",
    "छैसट्ठी",
    "सतसट्ठी",
    "अठसट्ठी",
    "उनन्सत्तरी",
    "सत्तरी",
    "एकहत्तर",
    "बहत्तर",
    "त्रिहत्तर",
    "चौहत्तर",
    "पचहत्तर",
    "छयहत्तर",
    "सतहत्तर",
    "अठहत्तर",
    "उनासी",
    "असी",
    "एकासी",
    "बयासी",
    "त्रियासी",
    "चौरासी",
    "पचासी",
    "छयासी",
    "सतासी",
    "अठासी",
    "उनान्नब्बे",
    "नब्बे",
    "एकानब्बे",
    "बयानब्बे",
    "त्रियानब्बे",
    "चौरानब्बे",
    "पन्चानब्बे",
    "छयानब्बे",
    "सन्तानब्बे",
    "अन्ठानब्बे",
    "उनान्सय",
]
UNITS = [
    (10**11, "खर्ब"),
    (10**9, "अर्ब"),
    (10**7, "करोड"),
    (10**5, "लाख"),
    (1000, "हजार"),
    (100, "सय"),
]
MONTHS = [
    "जनवरी",
    "फेब्रुअरी",
    "मार्च",
    "अप्रिल",
    "मे",
    "जुन",
    "जुलाई",
    "अगस्ट",
    "सेप्टेम्बर",
    "अक्टोबर",
    "नोभेम्बर",
    "डिसेम्बर",
]
BS = [
    "वैशाख",
    "जेठ",
    "असार",
    "साउन",
    "भदौ",
    "असोज",
    "कात्तिक",
    "मंसिर",
    "पुस",
    "माघ",
    "फागुन",
    "चैत",
]
LETTERS = dict(
    zip(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        [
            "ए",
            "बी",
            "सी",
            "डी",
            "ई",
            "एफ",
            "जी",
            "एच",
            "आई",
            "जे",
            "के",
            "एल",
            "एम",
            "एन",
            "ओ",
            "पी",
            "क्यू",
            "आर",
            "एस",
            "टी",
            "यू",
            "भी",
            "डब्ल्यू",
            "एक्स",
            "वाई",
            "जेड",
        ],
        strict=True,
    )
)
WORDS = {
    "wifi": "वाइफाइ",
    "internet": "इन्टरनेट",
    "online": "अनलाइन",
    "offline": "अफलाइन",
    "presentation": "प्रेजेन्टेसन",
    "feedback": "फिडब्याक",
    "meeting": "मिटिङ",
    "office": "अफिस",
    "email": "इमेल",
    "phone": "फोन",
    "mobile": "मोबाइल",
    "laptop": "ल्यापटप",
    "computer": "कम्प्युटर",
    "google": "गुगल",
    "youtube": "युट्युब",
    "facebook": "फेसबुक",
    "instagram": "इन्स्टाग्राम",
    "whatsapp": "ह्वाट्सएप",
    "chatgpt": "च्याट जी पी टी",
    "openai": "ओपन ए आई",
    "github": "गिटहब",
    "zoom": "जुम",
    "app": "एप",
    "nepal": "नेपाल",
    "kathmandu": "काठमाडौं",
    "hello": "हेलो",
    "thank": "थ्याङ्क",
    "you": "यु",
    "bus": "बस",
    "ticket": "टिकट",
    "bank": "बैंक",
    "school": "स्कुल",
    "coffee": "कफी",
    "time": "टाइम",
    "payment": "पेमेन्ट",
    "update": "अपडेट",
    "message": "मेसेज",
    "link": "लिङ्क",
    "download": "डाउनलोड",
    "file": "फाइल",
    "send": "सेन्ड",
    "model": "मोडेल",
    "test": "टेस्ट",
    "iphone": "आइफोन",
    "nepali": "नेपाली",
    "english": "इङ्लिस",
    "price": "प्राइस",
    "discount": "डिस्काउन्ट",
    "percent": "प्रतिशत",
}


def digits(s):
    return " ".join(NUM[int(c)] for c in s)


def number(n):
    if not 0 <= n < 10**13:
        raise ValueError("Use amounts below 100 खर्ब.")
    if n < 100:
        return NUM[n]
    for unit, label in UNITS:
        if n >= unit:
            q, r = divmod(n, unit)
            return number(q) + " " + label + (" " + number(r) if r else "")


def day(m):
    y, mo, d = map(int, m.group("ymd").replace("/", "-").split("-"))
    if m["bs"]:
        if not (y and 1 <= mo <= 12 and 1 <= d <= 32):
            raise ValueError("Check the Bikram Sambat date.")
        return f"विक्रम संवत् {number(y)} {BS[mo - 1]} {number(d)} गते"
    try:
        date(y, mo, d)
    except ValueError as e:
        raise ValueError("Check the Gregorian date.") from e
    return f"{number(d)} {MONTHS[mo - 1]} {number(y)}"


def clock(m):
    h, minute = map(int, m["clock"].split(":"))
    ampm = (m["ampm"] or "").upper()
    if minute > 59 or h > 23 or (ampm and not 1 <= h <= 12):
        raise ValueError("Check the time.")
    if ampm:
        h = h % 12 + 12 * (ampm == "PM")
    prefix = (
        "राति"
        if h < 4 or h >= 20
        else "बिहान"
        if h < 12
        else "दिउँसो"
        if h < 17
        else "साँझ"
    )
    hour = number(h % 12 or 12)
    return (
        prefix
        + " "
        + (
            "साढे " + hour + " बजे"
            if minute == 30
            else hour + " बजे" + (" " + number(minute) + " मिनेट" if minute else "")
        )
    )


def amount(m):
    whole, _, fraction = m["amount"].partition(".")
    if "," in whole and not re.fullmatch(
        r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,2}(?:,[0-9]{2})+,[0-9]{3})", whole
    ):
        raise ValueError("Check the comma grouping in the number.")
    s = whole.replace(",", "")
    currency = m["currency"]
    if currency:
        if len(fraction) > 2 or m["percent"]:
            raise ValueError("Check the currency amount.")
        major, minor = (
            ("डलर", "सेन्ट") if currency.upper() in ("USD", "$") else ("रुपैयाँ", "पैसा")
        )
        cents = int(fraction.ljust(2, "0"))
        return (
            number(int(s))
            + " "
            + major
            + (" " + number(cents) + " " + minor if cents else "")
        )
    word = (
        digits(s)
        if len(s) > 1
        and (
            s.startswith("0")
            or (
                len(s) == 10
                and s.startswith(("97", "98"))
                and not fraction
                and "," not in whole
            )
        )
        else number(int(s))
    )
    if fraction:
        word += " दशमलव " + digits(fraction)
    return word + (" प्रतिशत" if m["percent"] else "")


TOKEN = re.compile(
    r"(?:(?P<bs>BS|वि\.?\s*सं\.?)\s*)?(?P<ymd>[0-9]{4}(?P<sep>[-/])[0-9]{1,2}(?P=sep)[0-9]{1,2})(?![0-9])"
    r"|(?P<clock>[0-9]{1,2}:[0-9]{2})(?![0-9])(?:\s*(?P<ampm>AM|PM)(?![A-Za-z]))?(?:\s*बजे)?"
    r"|(?P<minus>[-−])?(?:(?P<currency>(?<![\u0900-\u097f])र[ुू]\.?|NPR|USD|\$)\s*)?(?P<amount>[0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?)(?P<percent>\s*%)?"
    r"|(?P<english>[a-z]+)",
    re.IGNORECASE | re.ASCII,
)


def replace(m):
    if m["ymd"]:
        word = day(m)
    elif m["clock"]:
        word = clock(m)
        period, rest = word.split(" ", 1)
        if re.search(r"(?<![ऀ-ॿ])" + period + r"\s*$", m.string[:m.start()]):
            word = rest
    elif m["english"]:
        s = m["english"]
        word = WORDS.get(s.lower())
        if word is None:
            if not s.isupper() and s.lower() not in {
                "ai",
                "sms",
                "usb",
                "gps",
                "tv",
                "atm",
                "pdf",
                "otp",
            }:
                raise ValueError(f"Write “{s}” in Nepali for pronunciation.")
            word = " ".join(LETTERS[c] for c in s.upper())
        return " " + word
    else:
        word = ("ऋणात्मक " if m["minus"] else "") + amount(m)
    return " " + word + " "


def expand(text, *, limit=160, groups=None):
    if not isinstance(text, str) or not text.strip() or len(text) > limit:
        raise ValueError(f"Enter 1–{limit} characters.")
    s = (
        unicodedata.normalize("NFC", text)
        .replace("\u200d", "")
        .replace("\u200c", "")
        .translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    )
    s = re.sub(r"(?i)(?<![a-z])wi-fi(?![a-z])", "wifi", s)
    s = re.sub(r"(?i)\be-mail\b", "email", s)
    s = re.sub(r"(?<![\u0900-\u097f])(रु|रू)\.(?=[0-9])", r"\1 ", s)
    s = re.sub(
        r"(?i)([0-9]{1,2}:[0-9]{2}(?:\s*(?:AM|PM))?)\s*मा(?=\s|[।,?!]|$)", r"\1", s
    )
    if re.search(r"[0-9]{3,}:[0-9]|[0-9]:[0-9]{3,}", s):
        raise ValueError("Use HH:MM for clock times.")
    check = re.sub(
        r"(?<![0-9])[0-9]{4}([/-])[0-9]{1,2}\1[0-9]{1,2}(?![0-9])", "DATE", s
    )
    if re.search(
        r"[0-9][/-][0-9]|[0-9]\.[0-9]+\.[0-9]|[0-9]+:[0-9]+:|(?<![0-9])\.[0-9]", check
    ):
        raise ValueError("Use YYYY-MM-DD for dates and a leading zero for decimals.")
    def collect(match):
        phrase = replace(match)
        if groups is not None and not match["english"]:
            groups.append(phrase.split())
        return phrase

    s = " ".join(TOKEN.sub(collect, s).split())
    if (
        re.search(r"[:/][0-9]|[0-9]|[%$]", s)
        or re.search(r"[0-9]:[0-9]", check)
        and ":" in s
    ):
        raise ValueError("Check the time or number format.")
    s = re.sub(r"गते (?:मा|गते)(?=\s|[।,?!]|$)", "गते", s)
    s = re.sub(r" +([।,?!])", r"\1", s)
    if len(s) > limit:
        raise ValueError(
            f"Expanded text exceeds {limit} characters. Try a shorter sentence."
        )
    return s
