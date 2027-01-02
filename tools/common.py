"""Shared helpers for the maintenance tools. The lists in tools/pages/ are the only source of labels.

Every tool works on the Squeezebox Jukebox. Add --page plucky or --page windy to work on that page instead.
--page all is the Music Jukebox on the main address, which joins the three (made by build_all.py, no data of its own).
"""
import json, re, sys, unicodedata
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent
PAGE = ""
if "--page" in sys.argv:
    at = sys.argv.index("--page")
    PAGE = sys.argv[at + 1] if at + 1 < len(sys.argv) else "?"
    del sys.argv[at:at + 2]
FOLDER = {"": "squeezebox", "plucky": "plucky", "windy": "windy", "all": ""}  # where each page stands
# What differs per page: words for the search bar, names of instruments in Taiwan, words for the browser test
SETTINGS = json.loads((TOP / "tools/data/pages.json").read_text(encoding="utf-8"))
if PAGE not in SETTINGS:
    sys.exit("--page must be one of: " + ", ".join(p for p in SETTINGS if p))
SETTINGS = SETTINGS[PAGE]
ROOT = TOP / FOLDER[PAGE]
source = lambda name: TOP / "tools/pages" / f"{name}.html.txt"  # the page from which the public one in new/ is made
SOURCE = source(FOLDER[PAGE] or "all")
LANGS = "nl fr de it es pt br ru zh tw ja ko".split()  # English lives in index.html


def load(name):
    if PAGE == "all" and not (ROOT / name).exists():  # the joint page has no data of its own
        return joined()[name] if name in ("tracks.json", "people.json", "albums.json", "composers.json") else json.loads((TOP / "squeezebox" / name).read_text(encoding="utf-8"))
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


JOINED = {}


def joined():
    """The data of the three pages in one list, as join() in index.html of the joint page makes it (needed for the checks only)."""
    if JOINED:
        return JOINED
    html = source("all").read_text(encoding="utf-8")
    offset, place = json.loads(re.search(r"IO=(\[.*?\])", html)[1]), json.loads(re.search(r"SM=(\[\[.*?\]\])", html)[1])
    rows, seen, works, at, names, number, top, other, sheets, linked = [], {}, [], {}, [], {}, [], {}, [], {}
    pos = lambda n: number.setdefault(n, len(number))
    for b, folder in enumerate(("squeezebox/", "plucky/", "windy/")):
        get = lambda f: json.loads((TOP / (folder + f)).read_text(encoding="utf-8"))
        tracks, people, used, found = get("tracks.json"), get("people.json"), set(), {}
        n, r = people["n"], people["r"]
        for x in r:
            if x[3] >= 0:
                for m in x[1]:
                    c = found.setdefault(x[3], {})
                    c[m] = c.get(m, 0) + 1
        piece = []
        for i, title in enumerate(people["w"]):
            c = found.get(i)
            m = n[max(c, key=c.get)] if c else ""
            key = plain(title.replace(f" ({m})", "", 1)) + "|" + (plain(m) if m else f"{b} {i}")
            while key in used:
                key += "+"
            used.add(key)
            if key not in at:
                at[key] = len(works)
                works.append(title)
            piece.append(at[key])
        top += [n[x] for x in people["c"]]
        other.update(people.get("o", {}))
        for i, (t, x) in enumerate(zip(tracks, r)):
            styles, w = [place[b][s] for s in t[4]], piece[x[3]] if x[3] >= 0 else -1
            if t[0] in seen:
                old = seen[t[0]]
                old[1][4] = sorted({*old[1][4], *styles})
                old[2][3] = w if old[2][3] < 0 else old[2][3]
                continue
            row = [(i + .5) / len(tracks), [t[0], t[1], t[2], t[3] + offset[b], styles, t[5], t[6]],
                   [[pos(n[y]) for y in x[0]] if x[0] else x[0], [pos(n[y]) for y in x[1]], x[2], w, [pos(n[y]) for y in x[4]], x[5]]]
            seen[t[0]] = row
            rows.append(row)
        for period in get("composers.json")["p"]:
            for c in period[3]:
                linked.setdefault((c[0], c[1]), c)
                linked[c[0], c[1]][4] = linked[c[0], c[1]][4] or c[4]
    rows.sort(key=lambda x: x[0])
    names = list(number)
    JOINED.update({"tracks.json": [x[1] for x in rows], "albums.json": {"a": [], "t": []}, "composers.json": {"p": [["", "", "", list(linked.values())]]},
                   "people.json": {"n": names, "w": works, "r": [x[2] for x in rows], "c": [number[x] for x in dict.fromkeys(top) if x in number], "v": {},
                                   "o": {k: v for k, v in other.items() if k in number or k in {x[1][2] for x in rows}}}})
    return JOINED


def save(name, data):
    """Compact JSON, the way the site ships it."""
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (ROOT / name).write_text(text, encoding="utf-8")


def page():
    return SOURCE.read_text(encoding="utf-8")


def js_list(name, html=None):
    """Reads `const NAME=[...]` (or an object after `NAME=`) from the page in tools/pages/."""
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
