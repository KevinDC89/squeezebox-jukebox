#!/usr/bin/env python3
"""Adds tracks from a JSON file to tracks.json and people.json.

  python3 tools/add_tracks.py new.json           shows what would happen
  python3 tools/add_tracks.py new.json --write   writes it, and updates the number of recordings

new.json is a list of objects. Only id, title and artist are required:

A video with several pieces gets one object per piece: "id": "ptkuDvL1y0w" for the first, "ptkuDvL1y0w.2"
for the second, "ptkuDvL1y0w.3@95" for a third piece that starts at 95 seconds.

  {"id": "ptkuDvL1y0w", "title": "Il Viaggio", "artist": "Alessandro Ambrosi",
   "kind": "album",                       video (default), album, spotify or deezer (only on that service)
   "instrument": "Accordion",             a name from INS in index.html (default Accordion)
   "styles": ["Concert accordion"],       names from STY
   "forms": ["Waltz"],                    names from DAN; a general form is added by itself
   "album": "...",                        title of the album; tools/albums.py looks it up for album tracks
   "performers": ["..."],                 only when they differ from "artist"; [] = unknown, shown as "-"
   "composers": ["..."], "arrangers": ["..."],
   "arrangement": true,                   default: true when there is an arranger
   "likely": true,                        the composer was taken over from recordings with the same title
   "piece": "Libertango"}                 links "other versions"; an existing title from people.json,
                                          a new title, or the id of a listed version
"""
import json, re, sys
from common import ROOT, TOP, labels, load, page, plain, save
from same_names import table

KINDS = {"video": 0, "album": 1, "spotify": 2, "deezer": 3}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    new = json.loads(open(sys.argv[1], encoding="utf-8").read())
    lab, tracks, people = labels(), load("tracks.json"), load("people.json")
    names, works, rows = people["n"], people["w"], people["r"]
    albums = load("albums.json")
    same = table()  # other spellings of people that are listed
    seen, at = {t[0] for t in tracks}, {}
    for i, n in enumerate(names):
        at.setdefault(n, i)
    near = {}  # the same name with other accents, capitals or signs
    artists = {t[2] for t in tracks}
    for n in [*names, *artists]:
        near.setdefault(plain(n), n)
    before, new_names, new_works = len(tracks), [], []

    def pos(kind, values):
        out = []
        for v in values:
            if v not in lab[kind]:
                sys.exit(f"{v!r} is not in {kind}. Add it to index.html first (see CLAUDE.md), or correct it.")
            out.append(lab[kind].index(v))
        return out

    def spelling(n):
        n = same.get(n.strip(), n.strip())
        if n not in at and n not in artists and plain(n) in near and near[plain(n)] != n:
            print(f"{n!r} becomes {near[plain(n)]!r}, as it is listed already")
            n = near[plain(n)]
        return n

    def person(n):
        n = spelling(n)
        if n not in at:
            at[n] = len(names)
            names.append(n)
            new_names.append(n)
        return at[n]

    row_of = {t[0]: i for i, t in enumerate(tracks)}

    def piece(title):
        if title in row_of:  # id of a listed track: join its other versions
            if rows[row_of[title]][3] < 0:
                sys.exit(f"{title} has no other versions yet; give the title of the piece")
            return rows[row_of[title]][3]
        if works.count(title) > 1:
            sys.exit(f"{title!r} is the title of several pieces; give the id of a track that is already linked")
        if title not in works:
            works.append(title)
            new_works.append(title)
        return works.index(title)

    for x in new:
        if x["id"] in seen:
            print("already listed:", x["id"], x["title"])
            continue
        seen.add(x["id"])
        forms = pos("TYP", x.get("forms", []))
        for f in list(forms):  # "Musette waltz" also counts as "Waltz"
            forms += [p for p, kids in lab["KID"].items() if f in kids and p not in forms]
        x["artist"] = spelling(x["artist"])
        tracks.append([x["id"], x["title"].strip(), x["artist"], pos("INS", [x.get("instrument", "Accordion")])[0],
                       pos("STY", x.get("styles", [])), KINDS[x.get("kind", "video")], sorted(forms)])
        arrangers = [person(n) for n in x.get("arrangers", [])]
        performers = [spelling(n) for n in x.get("performers", [x["artist"]])]
        rows.append([0 if performers == [x["artist"]] else [person(n) for n in performers],
                     [person(n) for n in x.get("composers", [])], int(x.get("likely", False)), piece(x["piece"]) if x.get("piece") else -1,
                     arrangers, int(x.get("arrangement", bool(arrangers)))])
        title = x.get("album", "")
        if title and title not in [a[0] for a in albums["a"]]:
            albums["a"].append([title, "", ""])
        albums["t"].append([a[0] for a in albums["a"]].index(title) if title else -1)
        print("add:", x["id"], x["title"], "|", x["artist"])

    print(f"\n{before:,} -> {len(tracks):,} tracks")
    if new_names:
        print("new names (check the spelling against people.json):", ", ".join(new_names))
    if new_works:
        print("new pieces for 'other versions':", ", ".join(new_works))
    if "--write" not in sys.argv:
        print("Nothing written. Add --write to save.")
        return
    save("tracks.json", tracks)
    save("people.json", people)
    save("albums.json", albums)
    for path in (ROOT / "index.html", TOP / "README.md"):
        path.write_text(path.read_text(encoding="utf-8").replace(f"{before:,}", f"{len(tracks):,}"), encoding="utf-8")
    print("Written. Now run: python3 tools/check.py")


main()
