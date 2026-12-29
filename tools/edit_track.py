#!/usr/bin/env python3
"""Corrects one track. Lists are complete replacements, separated by ";" (empty = none).

  python3 tools/edit_track.py ID                                       shows the record
  python3 tools/edit_track.py ID --composers "Franck Angelis" --arrangers "" --write
  python3 tools/edit_track.py ID --remove --write

Options: --title --artist --instrument --styles --forms --performers --composers --arrangers
         --arrangement 0|1  --likely 0|1  --piece "title" or the id of a listed version (empty = no other versions)
"""
import argparse
from common import ROOT, TOP, labels, load, save
from same_names import table

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("id")
for o in "title artist instrument styles forms performers composers arrangers arrangement likely piece".split():
    p.add_argument("--" + o)
p.add_argument("--remove", action="store_true")
p.add_argument("--write", action="store_true")
a = p.parse_args()
lab, tracks, people = labels(), load("tracks.json"), load("people.json")
same = table()  # tools/data/same_names.json
names, works = people["n"], people["w"]
n = next((i for i, t in enumerate(tracks) if t[0] == a.id), None)
if n is None:
    p.exit(1, "not listed\n")
t, r = tracks[n], people["r"][n]


def show():
    who = lambda x: "; ".join(names[i] for i in x or []) or "-"
    print(f"row {n}\n title       {t[1]}\n artist      {t[2]}\n performers  {who(r[0])}\n composers   {who(r[1])}"
          f"{' (likely)' if r[2] else ''}\n arrangers   {who(r[4])}\n arrangement {r[5]}\n instrument  {lab['INS'][t[3]]}"
          f"\n styles      {'; '.join(lab['STY'][s] for s in t[4]) or '-'}\n forms       {'; '.join(lab['TYP'][f] for f in t[6]) or '-'}"
          f"\n piece       {works[r[3]] if r[3] >= 0 else '-'}")


def many(text, values, grow=False):
    out = []
    for v in filter(None, (x.strip() for x in text.split(";"))):
        v = same.get(v, v) if values is names else v  # one spelling per person
        if v not in values:
            if not grow:
                p.exit(1, f"{v!r} is not a known label\n")
            values.append(v)
            print("new name:", v)
        out.append(values.index(v))
    return out


show()
if a.title: t[1] = a.title
if a.artist: t[2] = same.get(a.artist, a.artist)
if a.instrument: t[3] = many(a.instrument, lab["INS"])[0]
if a.styles is not None: t[4] = many(a.styles, lab["STY"])
if a.forms is not None:
    t[6] = many(a.forms, lab["TYP"])
    t[6] += [g for g, kids in lab["KID"].items() if g not in t[6] and set(kids) & set(t[6])]  # general form comes along
    t[6].sort()
if a.performers is not None: r[0] = many(a.performers, names, True) or 0
if a.composers is not None: r[1], r[2] = many(a.composers, names, True), 0
if a.arrangers is not None: r[4] = many(a.arrangers, names, True)
if a.likely is not None: r[2] = int(a.likely)
if a.arrangement is not None: r[5] = int(a.arrangement)
if a.piece is not None:
    other = next((i for i, x in enumerate(tracks) if x[0] == a.piece), None)
    if other is not None:  # id of a listed version: join it
        r[3] = people["r"][other][3]
    elif works.count(a.piece) > 1:
        p.exit(1, "several pieces have this title; give the id of a track that is already linked\n")
    else:
        r[3] = many(a.piece, works, True)[0] if a.piece else -1
before = len(tracks)
if a.remove:
    albums = load("albums.json")
    del tracks[n], people["r"][n], albums["t"][n]
    # v is keyed by row number, so everything after the removed row moves up
    people["v"] = {str(int(k) - (int(k) > n)): v for k, v in people["v"].items() if int(k) != n}
    print("\nremoved")
else:
    print()
    show()
if a.write:
    save("tracks.json", tracks)
    save("people.json", people)
    if a.remove:
        save("albums.json", albums)
        for f in (ROOT / "index.html", TOP / "README.md"):
            f.write_text(f.read_text(encoding="utf-8").replace(f"{before:,}", f"{len(tracks):,}"), encoding="utf-8")
    print("\nWritten. Now run: python3 tools/check.py")
else:
    print("\nNothing written. Add --write to save.")
