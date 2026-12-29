"""Shared helpers for the maintenance tools. The lists in index.html are the only source of labels.

Every tool works on the Squeezebox Jukebox. Add --page plucky or --page windy to work on that page instead.
"""
import json, re, sys, unicodedata
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent
PAGE = ""
if "--page" in sys.argv:
    at = sys.argv.index("--page")
    PAGE = sys.argv[at + 1] if at + 1 < len(sys.argv) else "?"
    del sys.argv[at:at + 2]
ROOT = TOP / PAGE
# What differs per page: words for the search bar, names of instruments in Taiwan, words for the browser test
SETTINGS = json.loads((TOP / "tools/data/pages.json").read_text(encoding="utf-8"))
if PAGE not in SETTINGS:
    sys.exit("--page must be one of: " + ", ".join(p for p in SETTINGS if p))
SETTINGS = SETTINGS[PAGE]
LANGS = "nl fr de it es pt br ru zh tw ja ko".split()  # English lives in index.html


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def save(name, data):
    """Compact JSON, the way the site ships it."""
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (ROOT / name).write_text(text, encoding="utf-8")


def page():
    return (ROOT / "index.html").read_text(encoding="utf-8")


def js_list(name, html=None):
    """Reads `const NAME=[...]` (or an object after `NAME=`) from index.html."""
    html = html or page()
    if name == "INS":  # single-quoted list
        body = re.search(r"const INS=\[(.*?)\]\n", html)[1]
        return re.findall(r"'([^']*)'", body)
    match = re.search(r"(?:const |,)" + name + r"=(?=[\[{])", html)
    return json.JSONDecoder().raw_decode(html[match.end():])[0]


def labels():
    html = page()
    dan = js_list("DAN", html)
    return {"INS": js_list("INS", html), "STY": js_list("STY", html), "GRP": js_list("GRP", html),
            "DAN": dan, "TYP": [f for g in dan for f in g[1]],
            "KID": {int(k): v for k, v in js_list("KID", html).items()}}


LETTERS = str.maketrans({"ø": "o", "ł": "l", "đ": "d", "ð": "d", "ı": "i", "ß": "ss", "æ": "ae", "œ": "oe", "þ": "th"})  # LT in index.html


def plain(text):
    """Same as plain() in index.html: no accents, lower case, ø as o and so on, only letters and digits."""
    text = re.sub("[\u0300-\u036f]", "", unicodedata.normalize("NFKD", text)).lower().translate(LETTERS)
    text = "".join(c if unicodedata.category(c)[0] in "LNM" else " " for c in text)
    return re.sub(r"\s+", " ", text).strip()
