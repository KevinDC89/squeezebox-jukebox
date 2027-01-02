#!/usr/bin/env python3
"""Builds the main page of the site, The Music Jukebox: one search bar over the recordings of the three pages.

  python3 tools/build_all.py

Its index.html and lang/ in the main folder are not edited by hand. The page is made from squeezebox/index.html, with the
lists of the three pages joined, and it loads the data files of the three pages themselves. So new recordings appear there without any
work; run this script after a change to index.html, to a list of labels or to a translation on any of the three pages.
Its own texts, with translations, are in tools/data/all-texts.json.
"""
import json, re, subprocess, sys
from common import LANGS, TOP, js_list, plain, source

BOXES = [("squeezebox", "The Squeezebox Jukebox"), ("plucky", "The Plucky Jukebox"), ("windy", "The Windy Jukebox")]
OUT = TOP
SITE = "https://music-jukebox.gtschlckx.be/"
read = lambda path: (TOP / path).read_text(encoding="utf-8")
data = lambda path: json.loads(read(path))
short = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
html = [source(p).read_text(encoding="utf-8") for p, _ in BOXES]
TEXTS = data("tools/data/all-texts.json")
zh_done = [x for x in LANGS if x != "tw"]
words = {x: data(f"squeezebox/lang/{x}.json") for x in zh_done}
box_words = [{x: data(f"{p}/lang/{x}.json") for x in zh_done} for p, _ in BOXES]

# ---------- the lists of the three pages in one; those of the Squeezebox Jukebox keep their numbers
ins = [js_list("INS", h) for h in html]
sty = [js_list("STY", h) for h in html]
assert js_list("DAN", html[0]) == js_list("DAN", html[1]) == js_list("DAN", html[2]), "DAN must be the same on the three pages"
INS = sum(ins, [])
IO = [0, len(ins[0]), len(ins[0]) + len(ins[1])]
STY = list(dict.fromkeys(sum(sty, [])))
SM = [[STY.index(x) for x in s] for s in sty]
GROUPS = [
    ("Early & baroque", ["Early & baroque"]), ("Harpsichord", ["Harpsichord"]), ("Classical & romantic", ["Classical & romantic"]),
    ("Modern & minimal", ["Modern & minimal"]), ("Marches & bands", ["Marches & bands"]),
    ("Swing & jazz", ["Swing & jazz", "New Orleans & swing", "Bebop to free jazz", "Latin jazz & funk"]),
    ("Folk, blues & bluegrass", ["Folk, blues & bluegrass"]), ("French", ["French"]), ("Mediterranean", ["Mediterranean", "Flamenco, fado & Italy"]),
    ("Celtic, Nordic & Alpine", ["Celtic, Nordic & Alpine", "Celtic & zydeco", "Celtic & Nordic", "Nordic & Alpine"]),
    ("Russian & Balkan", ["Russian & Balkan", "Klezmer & Balkan"]), ("Africa, Mideast & more", ["Africa & Mideast", "World winds"]), ("Asia", ["Asia"]),
    ("Brazil & Latin", ["Brazil & Latin"]), ("Tango", ["Tango"]), ("Pop & screen", ["Pop & screen", "Pop, film & more"]),
    ("Punk, metal & dance", ["Punk, metal & dance"]), ("Ensembles", ["Ensembles"]), ("Recommended", ["Recommended"])]
PUT = {"Gypsy swing": "Swing & jazz", "Jazz": "Swing & jazz", "Blues": "Folk, blues & bluegrass", "Reggae & dub": "Folk, blues & bluegrass",
       "Ska & reggae": "Folk, blues & bluegrass", "Iberian folk": "Mediterranean", "Italian folk": "Mediterranean", "Bal folk & Breton": "French",
       "Tango nuevo": "Tango", "Ska": "Punk, metal & dance"}
GRP = [[name, []] for name, _ in GROUPS]
for h in html:
    for old, styles in js_list("GRP", h):
        for s in styles:
            if any(s in g[1] for g in GRP):
                continue
            home = PUT.get(s) or next((n for n, olds in GROUPS if old in olds), None)
            assert home, f"no place in GROUPS or PUT for {s!r} of {old!r}"
            next(g for g in GRP if g[0] == home)[1].append(s)
assert sorted(s for g in GRP for s in g[1]) == sorted(STY) and all(g[1] for g in GRP)
LINEUP = ["With plucked strings", "With wind instruments", "With other bellows and free reeds", "Plucked strings only", "With other plucked strings",
          "With bellows and free reeds", "With accordion", "Winds only", "With other winds", "Winds with plucked strings", "Winds with accordion"]
assert set(LINEUP) <= set(STY)

# instrument names in many languages: a word can stand for instruments on more than one page
names = {}


def known(b, word, numbers, limit=None):
    v = names.setdefault(plain(word), {}).setdefault(b, [[], None, word])
    v[0] = sorted({*v[0], *(i + IO[b] for i in numbers)})
    v[1] = [SM[b][x] for x in limit] if limit else None


def table(h, name):  # a list on a sister page: the names per instrument (D) and per region (R), with the instrument number last
    m = re.search(rf"(?:const |,){name}=(?=\[\[)", h)
    return json.JSONDecoder().raw_decode(h[m.end():])[0]


for b, h in enumerate(html):
    if b:  # as in the lines above NAMES on that page
        both = json.loads(re.search(r"known\(i<0\?(\[\d+,\d+\])", h)[1])
        for row in table(h, "D"):
            for w in ";".join(row[2]).split(";"):
                if plain(w.split("=")[0]):
                    known(b, w.split("=")[0], [row[3]])
        for row in table(h, "R"):
            for k, w in enumerate(row[1].split(";")):
                known(b, w, [both[k] if row[3] < 0 else row[3]])
    at = h.index("for(const x of n.split('|')")  # the list stands just before this loop
    for row in json.loads(h[h.rindex(" of [[", 0, at) + 4:at - 1]):
        for w in row[1].split("|"):
            known(b, w, row[0], row[2] if len(row) > 2 else None)
lines = {}
for found in names.values():
    numbers = sorted({i for v in found.values() for i in v[0]})
    limits = [v[1] for v in found.values()]
    limit = sorted({x for v in limits for x in v}) if all(limits) else None
    lines.setdefault(short([numbers, limit]), []).append(next(iter(found.values()))[2])
NAMES = [[json.loads(k)[0], "|".join(v)] + ([json.loads(k)[1]] if json.loads(k)[1] else []) for k, v in lines.items()]

# ---------- the page
h = html[0]


def rep(old, new, count=1):
    global h
    assert h.count(old) == count, f"{h.count(old)} times on the page instead of {count}: {old[:90]}"
    h = h.replace(old, new)


def between(start, end, new):
    global h
    i = h.index(start)
    j = h.index(end, i)
    h = h[:i] + new + h[j:]


def sentences(x):
    return [y for y in re.split(r"(?<=[.!?。？！])(?:\s+(?=[^a-zа-я])|(?=[^\s.!?。？！）」”\"<\d])|(?=<\d>))", x) if y]


def text(start):
    found = [k for k in words["nl"] if k.startswith(start)]
    assert len(found) == 1, (start, len(found))
    return found[0]


def own(english):
    for lang in zh_done:
        words[lang][english] = TEXTS[english][lang]
    return english


def swap(start, number, english):
    """Puts a text of this page in place of one sentence of an existing text, in every language; returns (old, new).
    number: 0 = the first sentence, -2 = the last but one. Some languages use one sentence more, so count from the nearest end."""
    old = text(start)
    parts = sentences(old)
    put = lambda p, x: [*p[:number % len(p)], x, *p[number % len(p) + 1:]]
    new = " ".join(put(parts, english))
    for lang in zh_done:
        words[lang][new] = ("" if lang in ("zh", "ja") else " ").join(put(sentences(words[lang][old]), TEXTS[english][lang]))
    return old, new


# head
total = sum(len(data(f"{p}/tracks.json")) for p, _ in BOXES)
ids = set()
for p, _ in BOXES:
    ids |= {t[0] for t in data(f"{p}/tracks.json")}
count = f"{len(ids):,}"
between("<!--", "<html", f"""<!--
  The Music Jukebox: one search bar over the three pages of this site.
  GENERATED by tools/build_all.py from tools/pages/squeezebox.html.txt. Do not edit this file: change that page or the script, and run it again.

  Copyright (C) 2026 KevinDC89. SPDX-License-Identifier: GPL-3.0-or-later
  Free software under the GNU General Public License, version 3 or later, WITHOUT ANY WARRANTY; see LICENSE.
  Texts, labels and lists in this file are data under CC BY-SA 4.0; see LICENSE-DATA.
-->
""")
between('<meta name="description"', "<!-- setLang()", f"""<meta name="description" content="One free search over more than 330,000 recordings of accordions and other free reeds, plucked strings and wind instruments. Search by title, performer, composer, arranger, style, dance or instrument, compare versions of the same piece, and play on YouTube, YT Music, Spotify or Deezer.">
<meta property="og:title" content="The Music Jukebox"><meta property="og:type" content="website"><meta property="og:description" content="Accordions, plucked strings and winds: more than 330,000 recordings behind one search bar, in 13 languages."><meta property="og:url" content="{SITE}"><meta property="og:image" content="{SITE}preview.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
""")
h = h.replace("The Squeezebox Jukebox", own("The Music Jukebox"))
rep("Squeezebox Jukebox: $", "Music Jukebox: $")
rep('href="../fonts/fonts.css"', 'href="fonts/fonts.css"')
rep(f"'{SITE}squeezebox/?lang='", f"'{SITE}?lang='")
between('<nav class="sib"', "</nav>", '<nav class="sib" aria-label="Other jukeboxes"><span>Other jukeboxes</span>' + "".join(f'<a href="{p}/">{n}</a>' for p, n in BOXES))
for i, (p, n) in enumerate(BOXES):
    for lang in zh_done:
        words[lang][n] = box_words[i][lang][n]
rep('href="../new/squeezebox/"', 'href="new/all/"')
# colours of this page
for a, b in (("#21090e", "#1b1024"), ("#56303a", "#4d3566"), ("#e5c3ca", "#dccbee"), ("#2c1218", "#2a1838"), ("#190a0d", "#140b1c"), ("#fbecee", "#f3ecfa"), ("#6d4a51", "#5d4a70"),
             ("#cfa9b0", "#bfa9d6"), ("#ecd5d9", "#ddd0ea"), ("#47222a", "#3d2a52"), ("#b80f2e", "#5b2a8c"), ("#9c0d27", "#43206b"), ("#a10c27", "#6a2aa8"), ("#ff9dac", "#d2b0ff"),
             ("#1d0a0e", "#1a0d26")):
    h = h.replace(a, b)
# introduction
rep('<p class="sub">Pushing, pulling and drawing air through bellows, reeds and buttons</p>', '<p class="sub">' + own("Pulling, pushing, plucking and blowing: all under one roof") + "</p>")
rep(text("Bach on a bayan"), own("Bellows, strings and breath: three jukeboxes, one search bar."))
between('<p><span id="tot">', "</p>", '<p><span id="tot">' + count + "</span>" + own("<0/> recordings to search at once, for everyone who can’t choose between squeezing, plucking and blowing.")[4:])
# the search bar comes first on this page, with a button that goes to the results
bar = re.search(r'<input id="q"[^>]*>', h)[0]
# The search bar stands below the picture, as on the other pages, but on a line of its own and with a button
rep('<div class="bar">' + bar, f'<div class="bar find">{bar}<button id="find">{text("Search everything")}</button></div>\n<div class="bar">')
rep("$('lot').onclick=lucky", "$('lot').onclick=lucky\n$('find').onclick=()=>{document.querySelector('.now').scrollIntoView();$('where').focus({preventScroll:true})}\n$('q').addEventListener('keydown',e=>{if(e.key=='Enter'&&!e.isComposing){e.preventDefault();$('find').onclick()}})")
rep(*swap("Do YouTube", -2, "Press a light on the jukebox, or type a tune, a player or the name of an instrument in your own language."))
between('<ul class="intro">', "</ul>", '<ul class="intro">\n' + "\n".join("<li>" + re.sub(r"<(/?)0>", r"<\1b>", own(k)) + "</li>" for k in TEXTS if re.match("<0>(Bellows|Plucked|Winds)", k)))
rep("Let the accordion sound", own("Let the jukebox sound"))
# explanations
rep(*swap("The folds of the accordion", 0, "The lights of the jukebox at the top hold more than 100 styles and line-ups, from medieval dances to free jazz and metal."))
rep("<dt>Pull open the folds</dt>", f"<dt>{own('Press the lights')}</dt>")
swap("Each fold", 0, "Each light switches on a group of styles.")
rep("Each fold opens a group of styles.", "Each light switches on a group of styles.")
rep(*swap("Do you miss a recording", 0, "Do you miss a recording with accordion, plucked strings or winds?"))
for start in ("<p><b>Recommended.</b>", "<p><b>Competition recordings.</b>"):
    between(start, "</p>\n", "")
    h = h.replace("</p>\n</p>\n", "</p>\n", 1)
rep("' ['+LG+']'", "' ['+LG+', all]'")
rep("localStorage.getItem('gone')", "localStorage.getItem('gone-all')")
rep("localStorage.setItem('gone',", "localStorage.setItem('gone-all',")
# ---------- one terminology: the instrument names and the playing terms of the three pages together
FAM = [re.sub(r"\s*[:：]\s*$", "", re.match("<0>(.*?)</0>", k)[1]) for k in TEXTS if re.match("<0>(Bellows|Plucked|Winds)", k)]
for n, k in zip(FAM, [k for k in TEXTS if re.match("<0>(Bellows|Plucked|Winds)", k)]):
    for lang in zh_done:
        words[lang][n] = re.sub(r"\s*[:：]\s*$", "", re.match("<0>(.*?)</0>", TEXTS[k][lang])[1])
# D [instrument, description, names per language, family]. The other two pages have one Portuguese, which gets the last place in L
langs_ = lambda x, name, first: json.JSONDecoder().raw_decode(x[re.search(rf'\b{name}=(?=\["{first}")', x).end():])[0]
D, R, F = [], [], []
for b, page_ in enumerate(html):
    codes = langs_(page_, "C", "nl")
    place = [langs_(html[0], "C", "nl").index(c) if c in langs_(html[0], "C", "nl") else 16 for c in codes]
    for row in table(page_, "D"):
        cells = [""] * 17
        for at_, names_ in zip(place, row[2]):
            cells[at_] = names_
        D.append([row[0], row[1], cells, b])
    R += [r[:3] for r in table(page_, "R")]
    F += [f for f in table(page_, "F") if f[0] not in {g[0] for g in F}]
L, C = langs_(html[0], "L", "Dutch") + ["Portuguese"], langs_(html[0], "C", "nl") + ["pt"]
terms = [data(f"{p}/terms.json") for p, _ in BOXES]
general = [t for t in terms[2] if t[2] != "b"]
assert all({t[0] for t in x if t[2] != "b"} == {t[0] for t in general} for x in terms), "a general term is missing on one of the pages"
number = str(len(general) + sum(t[2] == "b" for x in terms for t in x))
kinds = ["On accordion and harmonica", "On plucked strings", "On wind instruments"]
for lang in zh_done:
    for key in ([x for d in D for x in d[:2]] + [x for r in R for x in (r[0], r[2])] + [x for f in F for v in f[1] for x in v] + kinds
                + [t[4] for x in terms for t in x] + [t[0] for x in terms for t in x if t[5]]):
        if key not in words[lang] and not re.fullmatch(r"[A-Z]{2}(,[A-Z]{2})*", key):
            found = next((w[lang][key] for w in box_words if key in w[lang]), None)
            if found:
                words[lang][key] = found
between("{const D=[[", "\n", "{const " + ",".join(f"{k}={short(v)}" for k, v in (("D", D), ("R", R), ("L", L), ("C", C), ("F", F), ("FAM", FAM))))
rep("// HM: position in L", "// The three pages in one: D also has the family (FAM), and place 16 in L is the Portuguese of the two other pages.\n// HM: position in L")
between("RL.push(()=>{const h=HM[LG]", "$('nreg').innerHTML", """const RG=c=>{if(!/^[A-Z]{2}(,[A-Z]{2})*$/.test(c))return T(c);try{const n=new Intl.DisplayNames([loc()],{type:"region"});return c.split(",").map(x=>n.of(x)).join(", ")}catch{return c}}
const ORD=[0,1,2,3,4,5,6,7,8,9,16,10,11,12,13,14,15],own=d=>d[2][HM[LG]]?HM[LG]:16
RL.push(()=>{
document.querySelector('.jump').innerHTML=FAM.map((n,f)=>`<a href="#fam${f}">${T(n)}</a>`).join('')+`<a href="#streek">${T('Regional names')}</a><a href="#zelfde">${T('Same word, other instrument')}</a>`
$('nlist').innerHTML=FAM.map((n,f)=>`<h2 id="fam${f}">${T(n)}</h2><nav class="jumps" aria-label="${T(n)}">${D.map((d,i)=>d[3]==f?`<a href="#i${i}">${T(d[0])}</a>`:'').join('')}</nav>`+D.map((d,i)=>d[3]!=f?'':`<section class="ins" id="i${i}"><h3>${T(d[0])}</h3><p>${T(d[1])}</p><dl>${[own(d),...ORD.filter(k=>k!=own(d))].map(k=>d[2][k]?`<div><dt>${LNM(C[k],L[k])}</dt><dd>${nb(d[2][k],C[k])}</dd></div>`:'').join('')}</dl></section>`).join('')).join('')
""")
rep("`<tr><th scope=\"row\">${T(a)}</th><td>${nb(b)}</td>", "`<tr><th scope=\"row\">${RG(a)}</th><td>${nb(b)}</td>")
rep("`<div><dt>${T(a)}</dt><dd>${T(b)}</dd></div>`).join('')}</dl></section>`).join('')})", "`<div><dt>${RG(a)}</dt><dd>${T(b)}</dd></div>`).join('')}</dl></section>`).join('')})")
GO = "const a=e.target.closest('a');if(a){e.preventDefault();$(a.hash.slice(1)).scrollIntoView()}}"
rep("document.querySelector('.jump').onclick=e=>{" + GO, "$('names').addEventListener('click',e=>{" + GO.replace("'a'", "'.jump a,.jumps a'") + ")")
rep("</style></head><body>", ".nm h2{scroll-margin-top:8px}.jumps{display:flex;flex-wrap:wrap;gap:0 18px;margin:6px 0 10px}.jumps a{color:var(--link);display:inline-flex;align-items:center;min-height:44px;text-underline-offset:4px}</style></head><body>")
rep(text("One family, a hundred names"), own("Three families, more than a thousand names"))
rep(text("What accordions and their relatives are called"), own("What instruments are called in many languages, what they are used for, and where the same word means something else. Click a name to hear the instrument."))
for b, starts in ((1, ("Related instruments", "The harpsichord belongs")), (2, ("Related instruments",))):
    for start in starts:
        key = next(k for k in box_words[b]["nl"] if k.startswith(start))
        for lang in zh_done:
            words[lang][key] = box_words[b][lang][key]
        i = h.index("<p>", h.index(text("The Chinese names for bandoneon")) - 5)
        h = h[:i] + f"<p>{key}</p>\n" + h[i:]
i = h.index("</p>", h.index(text("The Chinese names for bandoneon"))) + 5
h = h[:i] + f"<p>{own('The names of plucked strings and winds were not checked one by one, and regional spellings differ.')}</p>\n" + h[i:]
# the playing terms: the general ones, and those of each family
rep('"b":"On accordion and harmonica"', '"b":"On accordion and harmonica","p":"On plucked strings","h":"On wind instruments"')
old, new = swap("130 words", -1, "Bellows, plucked strings and winds each have some of their own.")
rep(old, new.replace("130", number))
old, line = swap("What do allegretto", -2, "A separate page explains {n} terms, from tempo to playing techniques on bellows, strings and winds.")
rep(sentences(old)[1], sentences(line)[1].replace("{n}", number))
for lang in zh_done:
    for key, mark in ((new, "130"), (line, "{n}")):
        words[lang][key.replace(mark, number)] = words[lang].pop(key).replace(mark, number)

# lists
between("const INS=[", "\n", "const INS=[" + ",".join("'" + x.replace("'", "\\'") + "'" for x in INS) + "]")
between("const GRP=[", "\n", "const GRP=" + json.dumps(GRP, ensure_ascii=False))
between("const STY=[", "\n", "const STY=" + json.dumps(STY, ensure_ascii=False))
at = h.index("for(const x of n.split('|')")
h = h[:h.rindex(" of [[", 0, at) + 4] + short(NAMES) + h[at - 1:]
between("// ===== Labels: the data", "// GRP the folds", f"""// ===== Labels: the lists of the three pages in one =====
// BOX: the folders of the three pages. IO: what to add to an instrument number of each page. SM: the place in STY of every style of each page.
const BOX=['squeezebox/','plucky/','windy/'],IO={short(IO)},SM={short(SM)}
// BN: the three choices in the menu Instrument that stand for a whole family, b0 to b2
const BN={{b0:'{own("All bellows and free reeds")}',b1:'{own("All plucked strings")}',b2:'{own("All winds")}'}}
""")
rep("LNP=['With plucked strings','With wind instruments','With other bellows and free reeds']", "LNP=" + short(LINEUP))
# menu Instrument: per page, with the whole family on top. t.b is taken, so t.bx is the page (box), t.j the instrument on a second page
order = [[0, 1, 2, 13, 3, 9, 4, 5, 6, 7, 11, 10, 12, 8], list(range(len(ins[1]))), list(range(len(ins[2])))]
assert sorted(order[0]) == list(range(len(ins[0]))), "a new instrument: add it to `order`"
MENU = [[n, [i + IO[b] for i in order[b]]] for b, (_, n) in enumerate(BOXES)]
between("$('ins').insertAdjacentHTML('beforeend',[0,1,", "\n", f"const IMENU={short(MENU)}\n" + """$('ins').insertAdjacentHTML('beforeend',IMENU.map(([g,v],b)=>`<optgroup label="${esc(g)}"><option value="b${b}">${BN['b'+b]}</option>${v.map(i=>`<option value="${i}">${esc(INS[i])}</option>`).join('')}</optgroup>`).join(''))""")
rep("if(/^\\d+$/.test(o.value))o.textContent=T(INS[o.value])});", "if(/^\\d+$/.test(o.value))o.textContent=T(INS[o.value]);if(BN[o.value])o.textContent=T(BN[o.value])});document.querySelectorAll('#ins optgroup').forEach((g,i)=>g.label=T(IMENU[i][0]));")
rep("T(INS[v]||'Confirmed instruments')", "T(BN[v]||INS[v]||'Confirmed instruments')")
rep("v=='sure'?t.i!=8:t.i==v)", "v=='sure'?t.i!=8:BN[v]?t.bx==v[1]||t.by==v[1]:t.i==v||t.j==v)")
rep(":k=='com'?t.m:[t.i])SF[k]", ":k=='com'?t.m:[t.i,t.j,'b'+t.bx,'b'+t.by])SF[k]")
rep(":id=='com'?t.m:[t.i])c.set", ":id=='com'?t.m:t.j==null?[t.i]:[t.i,t.j])c.set")
rep("x.m.i.includes(t.i)&&", "(x.m.i.includes(t.i)||x.m.i.includes(t.j))&&")
rep("<small>${T(INS[t.i])}${t.a&&", "<small>${T(INS[t.i])}${t.j==null?'':', '+T(INS[t.j])}${t.a&&")
rep(".sort((a,b)=>I[b]-I[a]).map(i=>link({ins:i}", ".sort((a,b)=>I[b]-I[a]).slice(0,24).map(i=>link({ins:i}")
between("const REL={", "\n", "const REL=null")
# examples under the search bar
EX = [["Bach on bandoneon", {"com": "Johann Sebastian Bach", "ins": "1"}], ["Bach on theorbo", {"com": "Johann Sebastian Bach", "ins": str(IO[1] + ins[1].index("Theorbo & archlute"))}],
      ["kora duos", {"sel": ["Duo"], "ins": str(IO[1] + ins[1].index("Kora, ngoni & krar"))}], ["Vivaldi on recorder", {"com": "Antonio Vivaldi", "ins": str(IO[2] + ins[2].index("Recorder"))}],
      ["Balkan brass", {"sel": ["Balkan brass"]}]]
m = re.search(r"\[\['Bach on bandoneon'.*?\]\]\.map\(\(\[n,o\]\)", h)
h = h[:m.start()] + json.dumps(EX, ensure_ascii=False) + ".map(([n,o])" + h[m.end():]
# labels, groups and examples of the sister pages bring their translations along
for lang in zh_done:
    for key in INS + STY + [g[0] for g in GRP] + [e[0] for e in EX]:
        if key not in words[lang]:
            words[lang][key] = next((w[lang][key] for w in box_words if key in w[lang]), None) or (TEXTS[key][lang] if key in TEXTS else key)

# the number of composers on their own page
extra = {(c[0], c[1]) for p, _ in BOXES for q in data(f"{p}/composers.json")["p"] for c in q[3]}
few, many = f"{sum(len(q[3]) for q in data('squeezebox/composers.json')['p']):,}", f"{len(extra):,}"
old, first = text(few), "{n} composers from 840 to now, whether or not they have recordings here."
new = " ".join([first.replace("{n}", many)] + sentences(old)[1:])
rep(old, new)
for lang in zh_done:
    was = words[lang].pop(old)
    number = many.replace(",", re.search(rf"{few[0]}([.,\u00a0\u202f ]?){few[2:]}", was)[1])
    words[lang][new] = ("" if lang in ("zh", "ja") else " ").join([TEXTS[first][lang].replace("{n}", number)] + sentences(was)[-2 if lang == "ja" else -1:])

# loading: the data files of the three pages, joined
rep("get('composers.json')", "allComposers()")
rep("await(await allComposers()).json()", "await allComposers()")
rep("get('forms.json')", "get('squeezebox/forms.json')")
rep("await(await get('terms.json')).json()", "await allTerms()")
rep("get('links.json')", "get('squeezebox/links.json')")
between("    const [r,u]=await Promise.all([get('tracks.json')", "    typs()\n", """    await join()
    if($('com').length<3)$('com').insertAdjacentHTML('beforeend',[...KC].sort((a,b)=>last1(a)<last1(b)?-1:1).map(n=>`<option>${esc(n)}</option>`).join(''))
""")
rep("get('albums.json').then(r=>r.json()).then(j=>{AL=j;if($('ord').value=='l')order();draw();", "joinAlbums().then(()=>{if($('ord').value=='l')order();draw();")
rep("get('../regions.json')", "get('regions.json')")
i = h.index("// Joins tracks.json and people.json by position")
h = h[:i] + """// ===== The three pages in one list =====
// A recording that stands on two pages is shown once, with the labels of both. A piece with the same title and composer is the same piece on
// every page, so "other versions" also finds it on another family of instruments. ROWS: page and row of every recording, for the albums.
const last1=n=>plain(n).split(' ').at(-1)+' '+plain(n);let ROWS=[]
const join=async()=>{const R=await Promise.all(BOX.flatMap(p=>['tracks.json','people.json'].map(f=>get(p+f))));if(R.some(r=>!r.ok))throw 0
  WK=[];KC=new Set();const W=new Map(),seen=new Map(),L=[]
  for(const b of [0,1,2]){const A=await R[2*b].json(),H=await R[2*b+1].json(),C=H.w.map(()=>new Map()),used=new Set()
    for(const x of H.c)KC.add(H.n[x])
    for(const r of H.r)if(r[3]>=0)for(const m of r[1])C[r[3]].set(m,(C[r[3]].get(m)||0)+1)
    const piece=H.w.map((n,i)=>{const c=[...C[i]].sort((x,y)=>y[1]-x[1])[0],m=c?H.n[c[0]]:'';let k=plain(n.replace(` (${m})`,''))+'|'+(m?plain(m):b+' '+i);while(used.has(k))k+='+';used.add(k);if(!W.has(k)){W.set(k,WK.length);WK.push(n)}return W.get(k)})
    A.forEach(([id,t,a,i,s,c,y],n)=>{const [f0,m0,l,w0,g0,arr]=H.r[n],w=w0<0?-1:piece[w0],f=f0?f0.map(x=>H.n[x]):[a],m=m0.map(x=>H.n[x]),g=g0.map(x=>H.n[x]);s=s.map(x=>SM[b][x]);i+=IO[b]
      const words=[t,a,...f,...m,...g].concat([a,...f,...m,...g].map(n=>H.o?.[n]||''),INS[i],s.map(x=>STY[x]),y.map(x=>TYP[x]),WK[w]).join(' '),o=seen.get(id)
      if(o){o.s=[...new Set([...o.s,...s])];o.by=b;if(o.i!=i)o.j=i;o.k+=' '+plain(words);if(o.w<0)o.w=w;if(!o.m.length)o.m=m;return}
      const q={x:b?null:H.v?.[n],g,b:arr,id,t,a,i,s,c,y,f,m,l,w,v:norm(f[0]||a),bx:b,at:[b,n],r:(n+.5)/A.length,k:plain(words),z:plain(a+' '+t).replaceAll(' ','')};seen.set(id,q);L.push(q)})}
  L.sort((a,b)=>a.r-b.r);L.forEach((t,n)=>t.r=n+1);ROWS=L.map(t=>t.at);all=L}
const joinAlbums=async()=>{const J=await Promise.all(BOX.map(p=>get(p+'albums.json').then(r=>r.json()))),a=[],at=new Map(),N=J.map(j=>j.a.map(x=>{const k=x[1]||plain(x[0])+'|'+x[2];if(!at.has(k)){at.set(k,a.length);a.push(x)}return at.get(k)}))
  AL={a,t:ROWS.map(([b,n])=>{const k=J[b].t[n];return k<0?-1:N[b][k]})}}
// composers by period: the longest list, that of the Squeezebox Jukebox, with the composers and links that only another page has
// The playing terms of the three pages: the general ones once, and those for one family in a group of their own (b, p, h)
const allTerms=async()=>{const A=await Promise.all(BOX.map(p=>get(p+'terms.json').then(r=>r.json())));return [...A[2].filter(x=>x[2]!='b'),...A.flatMap((L,i)=>L.filter(x=>x[2]=='b').map(x=>[x[0],x[1],'bph'[i],...x.slice(3)]))]}
const allComposers=async()=>{const [C,...O]=await Promise.all(BOX.map(p=>get(p+'composers.json').then(r=>r.json()))),M=new Map(C.p.flatMap(p=>p[3]).map(x=>[x[0]+x[1],x]))
  for(const o of O)for(const p of o.p)for(const x of p[3]){const y=M.get(x[0]+x[1]);if(y)y[4]||=x[4];else{const q=C.p.find(z=>z[0]==p[0])[3],i=q.findIndex(z=>+z[1]>+x[1]);q.splice(i<0?q.length:i,0,x);M.set(x[0]+x[1],x)}}
  return C}
""" + h[i:]
rep("const [f0,m0,l,w,g0,b]=H.r[n]", "", 0)

def arch(i):  # how much lower a light starts, so that together they follow the round top (sizes on a wide screen)
    x = abs((i + .5) / len(GRP) * 2 - 1) * 385
    return round(150 - 150 * (1 - (x / 544) ** 2) ** .5)


# the picture: the accordion becomes a jukebox, its folds are lights
rep(".box{display:flex;height:clamp(230px,36vw,310px);margin-top:26px;filter:drop-shadow(0 14px 18px #0006)}", """.box{position:relative;display:flex;height:clamp(250px,37vw,330px);margin-top:26px;padding:clamp(22px,4vw,40px) 12px 14px;border-radius:min(50%,560px) min(50%,560px) 26px 26px/min(46%,150px) min(46%,150px) 26px 26px;background:linear-gradient(180deg,#5a2f16,#8a5426 30%,#5f3418 75%,#3a1d0c);box-shadow:inset 0 0 0 3px #f6d38a,inset 0 0 0 9px #7b3fc4,inset 0 0 0 12px #ffe9b5,0 14px 24px #0007}""")
rep(".l{border-radius:26px 6px 6px 26px}.r{border-radius:6px 26px 26px 6px;justify-content:flex-end}", ".case{margin-top:clamp(26px,5vw,56px)}.l{border-radius:60px 6px 6px 16px}.r{border-radius:6px 60px 16px 6px;justify-content:flex-end}.bar.find button{background:var(--pearl);color:var(--deep);border-color:var(--pearl)}.bar.find input{min-height:52px;font-size:18px}")
m = re.search(r"#folds button\{flex:1 1 0;.*?\}\n", h)
h = h[:m.start()] + """#folds button{--c:hsl(calc(var(--i,0)*19deg) 58% 37%);flex:1 1 0;padding:0;border:0;border-inline:1px solid #0007;border-radius:14px 14px 4px 4px;color:#fff;min-width:0;overflow:hidden;transition:flex-grow .35s,filter .2s;background:radial-gradient(90% 34% at 50% 0,#fff8,#fff0 70%),linear-gradient(90deg,#0009,#0000 35% 65%,#0009),var(--c)}
""" + "".join(f"#folds button:nth-child({i + 1}){{--i:{i};--m:{arch(i)}px}}" for i in range(len(GRP))) + "@media(min-width:701px){#folds button{margin-top:var(--m)}}\n" + h[m.end():]
rep("#folds{flex:1;display:flex;margin-block:9px}", "#folds{flex:1;display:flex;gap:2px;padding-inline:6px}")
rep("#folds button[aria-pressed=true]{flex-grow:2;background:linear-gradient(90deg,#6fc9b6,var(--pearl) 50%,#6fc9b6);color:var(--deep)}", "#folds button[aria-pressed=true]{flex-grow:2;background:radial-gradient(90% 60% at 50% 30%,#fff,#fff0),#ffe08a;color:var(--deep);filter:drop-shadow(0 0 10px #ffd35c)}")

# texts of the Squeezebox Jukebox that this page does not have
flat = lambda x: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip()
page, code = flat(h[:h.index("<script>")].replace("&amp;", "&")), h[h.index("<script>"):]
elsewhere = {f[5] for f in data("squeezebox/forms.json")} | {t[4] for x in terms for t in x}
for key in [k for k in words["nl"] if len(k) > 60 and k not in elsewhere and flat(k) not in page and k not in code]:
    for lang in zh_done:
        words[lang].pop(key, None)

# ---------- write
(OUT / "lang").mkdir(parents=True, exist_ok=True)
source("all").write_text(h, encoding="utf-8")
for lang in zh_done:
    (OUT / f"lang/{lang}.json").write_text(json.dumps(words[lang], ensure_ascii=False), encoding="utf-8")
search = {}
for b, (p, _) in enumerate(BOXES):
    for w, s, y, c in data(f"{p}/lang/search.json"):
        row = search.setdefault(w, [set(), set(), set()])
        row[0] |= {SM[b][x] for x in s}
        row[1] |= set(y)
        row[2] |= set(c)
(OUT / "lang/search.json").write_text(short([[w] + [sorted(x) for x in v] for w, v in search.items()]), encoding="utf-8")
subprocess.run([sys.executable, str(TOP / "tools/build_tw.py"), "--page", "all"], check=True)
print(f"The Music Jukebox: {count} recordings ({total - len(ids):,} stand on two pages), {len(INS)} instruments, {len(STY)} styles and line-ups in {len(GRP)} groups")
