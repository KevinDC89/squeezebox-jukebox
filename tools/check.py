#!/usr/bin/env python3
"""Checks data, labels and translations. Run before every commit; exit code 1 means something is wrong."""
import json, re, sys
from common import LANGS, PAGE, TOP, js_list, labels, load, page
from same_names import table

errors, warnings = [], []


def expect(ok, message):
    if not ok:
        errors.append(message)


lab, html = labels(), page()
tracks, people = load("tracks.json"), load("people.json")
names, works, rows = people["n"], people["w"], people["r"]

# --- tracks.json and people.json belong together row by row
expect(len(tracks) == len(rows), f"tracks.json has {len(tracks)} rows, people.json {len(rows)}")
ids = [t[0] for t in tracks]
expect(len(ids) == len(set(ids)), "double track ids: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1})[:5])
       if len(ids) != len(set(ids)) else "")
for n, t in enumerate(tracks):
    bad = (len(t) != 7 or not re.fullmatch(r"[\w-]{11}(\.\d+(@\d+)?)?" if t[5] < 2 else r"\w{22}" if t[5] == 2 else r"\d{1,15}", t[0]) or not t[1]
           or t[3] not in range(len(lab["INS"])) or t[5] not in (0, 1, 2, 3)
           or any(x not in range(len(lab["STY"])) for x in t[4]) or any(x not in range(len(lab["TYP"])) for x in t[6]))
    if bad:
        errors.append(f"tracks.json row {n}: {t}")
pieces = {}  # videos with several pieces: VIDEO, VIDEO.2, VIDEO.3@95
for t in tracks:
    if t[5] < 2:
        pieces.setdefault(t[0][:11], []).append(int(t[0][12:].split("@")[0]) if t[0][11:12] == "." else 1)
wrong = [v for v, p in pieces.items() if sorted(p) != list(range(1, len(p) + 1))]
expect(PAGE == "all" or not wrong, f"pieces of one video must be numbered 1, 2, 3: {wrong[:5]}")
for n, r in enumerate(rows):
    used = (r[0] or []) + r[1] + r[4]
    if len(r) != 6 or any(x not in range(len(names)) for x in used) or not -1 <= r[3] < len(works) \
            or r[2] not in (0, 1) or r[5] not in (0, 1):
        errors.append(f"people.json row {n}: {r}")
expect(len(names) == len(set(names)), "people.json: a name is listed twice in n")
other = table()
wrong = sorted({n for n in names + [t[2] for t in tracks] if n in other})
expect(not wrong, f"another spelling than in tools/data/same_names.json: {wrong[:5]}; run python3 tools/same_names.py --write")
expect(set(people.get("o", {})) <= set(names) | {t[2] for t in tracks}, "people.json o has a name that is not listed")
expect(all(0 <= int(k) < len(tracks) for k in people["v"]), "people.json v points outside the track list")

# --- labels
grouped = [s for g in lab["GRP"] for s in g[1]]
expect(sorted(grouped) == sorted(lab["STY"]), f"styles and folds differ: {set(grouped) ^ set(lab['STY'])}")
if PAGE == "all":
    expect(len(lab["GRP"]) < 21, "more than 20 lights do not fit in the picture")
elif PAGE:
    expect(len(lab["GRP"]) == 14, "the picture has 14 strings or keys, so GRP needs 14 groups")
else:
    expect(lab["GRP"][-1][0] == "Recommended", 'the last fold must be "Recommended"')
expect(len(lab["TYP"]) == len(set(lab["TYP"])), "a form is listed twice in DAN")
forms = load("forms.json")
terms = load("terms.json") if PAGE != "all" else [t for p in ("squeezebox", "plucky", "windy") for t in json.loads((TOP / p / "terms.json").read_text(encoding="utf-8"))]
expect(all(len(t) == 6 and t[2] in "tcdamobrw" for t in terms), "terms.json: wrong row")
expect(all(len(f) == 8 and isinstance(f[7], dict) and -1 <= f[6] < len(lab["TYP"]) for f in forms), "forms.json: wrong row")

albums = load("albums.json")
expect(PAGE == "all" or len(albums["t"]) == len(tracks), f"albums.json has {len(albums['t']):,} rows and tracks.json {len(tracks):,}; they must match row by row")
expect(all(-1 <= x < len(albums["a"]) for x in albums["t"]) and all(len(a) == 3 and a[0] for a in albums["a"]), "albums.json: wrong row")

regions = json.loads((TOP / "regions.json").read_text(encoding="utf-8"))  # where YouTube does not play something: one file for all pages
expect(all(len(r) == 3 and (r[0] == "*" or set(r[0].split()) <= set(regions["z"].values())) for r in regions["s"]), "regions.json: wrong row")
expect(all(len(v) == n for r in regions["s"] for v, n in [(a, 11) for a in r[1].split()] + [(v, 11) for v in r[2].split()]), "regions.json: a page or video number has the wrong length")

links = load("links.json")  # pages about composers: [languages with the same title, {language: title}, IMSLP page or 0, {letter of a music site: page number}]
CODES = set("en nl de fr es it pt ru zh ja ko".split())
expect(all(len(v) in (3, 4) and set(v[0].split()) | set(v[1]) <= CODES and (v[0] or v[1] or v[2] or v[3]) for v in links.values()), "links.json: wrong row")
expect({k for v in links.values() for k in (v[3] if len(v) > 3 else {})} <= set(re.findall(r"^(\w):\[", html, re.M)), "links.json uses a letter that MORE in index.html does not have")
expect("Johann Sebastian Bach" in links, "links.json has no Bach, so something went wrong")

linked = [c[4] for period in load("composers.json")["p"] for c in period[3] if c[4]]
expect(PAGE == "all" or all(n in names for n in linked), "composers.json links to a name that is not in people.json")
expect(len(linked) == len(set(linked)), "composers.json: two composers link to the recordings of one person: "
       + ", ".join(sorted({n for n in linked if linked.count(n) > 1})))

# --- translations: same keys everywhere, same placeholders and numbered tags
marks = lambda s: sorted(re.findall(r"\{\w\}|<s>", s)), lambda s: sorted(re.findall(r"<(\d)[/>]", s))
reference = load("lang/nl.json")
needed = set(re.findall(r"\bT\('((?:[^'\\]|\\.)*)'", html)) | {f[5] for f in forms} | set(lab["INS"]) \
    | {t[4] for t in terms} | {t[0] for t in terms if t[5]} \
    | {g[0] for g in lab["GRP"]} | {g[0] for g in lab["DAN"]}
same_everywhere = set() if PAGE else {"World Music Central picks"} | set(lab["GRP"][-1][1])  # names of awards and labels may stay as they are
for lang in LANGS:
    words = load(f"lang/{lang}.json")
    missing = [k for k in needed if k not in words and k not in same_everywhere]
    expect(not missing, f"{lang}: {len(missing)} texts without translation, such as {missing[:3]}")
    for s in lab["STY"]:
        expect(s in words or s in same_everywhere, f"{lang}: style {s!r} has no translation")
    lost = [k for k in reference if len(k) > 40 and k not in words]
    expect(not lost, f"{lang}: {len(lost)} long texts missing that Dutch has, such as {lost[:2]}")
    for key, value in words.items():
        expect(all(m(key) == m(value) for m in marks), f"{lang}: placeholders or <0> tags differ: {key[:60]!r}")

# --- texts on the page whose translation key no longer matches (changed English text)
fixed = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", k)).strip() for k in reference]
fixed = {f for f in fixed if len(f) > 60}
visible = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html[:html.index("<script>")]).replace("&amp;", "&"))
from_script = html[html.index("<script>"):]
for text in sorted(fixed):
    if text not in visible and text not in from_script and text not in {f[5] for f in forms} | {t[4] for t in terms}:
        warnings.append(f"translated, but not found on the page (changed or removed?): {text[:80]}")

# --- numbers and search words
count = f"{len(tracks):,}"
expect(f'id="tot">{count}<' in html, f"index.html must say {count} recordings")
expect(PAGE == "all" or count in (TOP / "README.md").read_text(encoding="utf-8"), f"README.md must say {count}")
search = load("lang/search.json")
expect(all(max(s[1], default=0) < len(lab["STY"]) and max(s[2], default=0) < len(lab["TYP"]) for s in search),
       "lang/search.json is out of date: run tools/build_search.py")

for w in warnings:
    print("note:", w)
errors = [e for e in errors if e]
for e in errors[:40]:
    print("ERROR:", e)
print(f"{count} tracks, {len(names):,} names, English + {len(LANGS)} translations: " + (f"{len(errors)} errors" if errors else "all fine"))
sys.exit(bool(errors))
