#!/usr/bin/env python3
"""Rebuilds lang/search.json: words in every language that stand for a style, a dance or form, or a composer.

Run it after changing lang/*.json, the style or form lists in index.html, or composer-names.txt and pages.json in tools/data.
Output: [[word, [style numbers], [form numbers], [composers]], ...]. Instrument names are in NAMES in index.html.
"""
import re
from common import LANGS, PAGE, SETTINGS, TOP, labels, load, plain, save

lab, table = labels(), {}
recommended = set() if PAGE else set(lab["GRP"][-1][1])
EAST_ASIAN = "[\u3040-\u9fff\uac00-\ud7af]"
SPLIT = r" & |, |、|与|與|・"
TOO_GENERAL = {plain(x) for x in "Brazil brasil brazilie nord noord norden norte north scandinavia tv others other andere".split()}


def add(word, kind, value):
    word = plain(word)
    if len(word) >= (2 if re.search(EAST_ASIAN, word) else 3):
        table.setdefault(word, {"s": set(), "y": set(), "c": set()})[kind].add(value)


def parts(text):
    """'Samba & bossa nova' also counts for 'samba' and for 'bossa nova'."""
    return re.split(SPLIT, re.sub(r"[（(].*", "", text))


for lang in ["en"] + LANGS:
    words = {x: x for x in lab["STY"] + lab["TYP"]} if lang == "en" else load(f"lang/{lang}.json")
    for i, style in enumerate(lab["STY"]):
        if style in words and style not in recommended:
            add(words[style], "s", i)
            if len(parts(words[style])) > 1:
                for q in parts(words[style]):
                    if plain(q) not in TOO_GENERAL:
                        add(q, "s", i)
    for i, form in enumerate(lab["TYP"]):
        if form in words:
            add(words[form], "y", i)
            add(re.sub(r"\s*[（(].*", "", words[form]), "y", i)
            if " & " in form and len(parts(words[form])) > 1:
                for q in parts(words[form]):
                    add(q, "y", i)

# Labels that people look for by an everyday word: label, words separated by ";" (tools/data/pages.json)
for label, words in SETTINGS["everyday"].items():
    for word in words.split(";") + [label] + [load(f"lang/{lang}.json").get(label, "") for lang in LANGS]:
        add(word, "s", lab["STY"].index(label))

names = set(load("people.json")["n"])
for line in (TOP / "tools/data/composer-names.txt").read_text(encoding="utf-8").splitlines():
    if line and not line.startswith("#"):
        name, others = line.split("=")
        if name not in names:
            if not PAGE:
                print("not in people.json:", name)
            continue
        for q in others.split(","):
            add(q, "c", name)

save("lang/search.json", [[w, sorted(v["s"]), sorted(v["y"]), sorted(v["c"])] for w, v in sorted(table.items())])
print(len(table), "search words written to lang/search.json")
