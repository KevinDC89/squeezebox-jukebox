#!/usr/bin/env python3
"""Keeps one spelling per person, so that all recordings of somebody stand together.

  python3 tools/same_names.py                                    shows what would change, and new names that look alike
  python3 tools/same_names.py --write                            applies tools/data/same_names.json to the data files
  python3 tools/same_names.py --join "Right name" "Other name"   adds a spelling to that file (then --write)
  python3 tools/same_names.py --page plucky --write              for a sister page

tools/data/same_names.json: {"name as shown": ["other spellings", ...]}, one file for the three pages.
Only join names that surely belong to one person: father and son, or two players with nearly the same name, stay apart.
Visitors still find somebody under another spelling: these words go into `o` in people.json, which only the search reads.
"""
import collections, json, re, sys
from common import ROOT, TOP, load, plain, save

FILE = TOP / "tools/data/same_names.json"
# Credits that say that nobody is named. As a performer they are left out; the first group tells that the piece is traditional.
TRADITIONAL = {"traditional", "trad", "tradicional", "tradycyjny", "traditionnel", "russian traditional", "trad norwegian", "tradizionala",
               "tradizionale", "tradicionalna", "народная песня", "traditional song", "russian traditional song", "tradicional mexicana",
               "tradicional serbia", "tradicional italiana", "traditional irish", "irish traditional irish traditional"}
NOBODY = TRADITIONAL | {"unknown artist", "unknown", "unknown artist 未知艺术家", "public domain", "dominio publico", "anonymous", "неизвестного композитора"}


def table():
    return {other: name for name, others in json.loads(FILE.read_text(encoding="utf-8")).items() for other in others}


def merge(tracks, people, to=None):
    """Changes tracks and people in place; returns the numbers of the changed rows."""
    to = table() if to is None else to
    names, changed = people["n"], []
    shown = [to.get(n, n) for n in names]
    at, order = {}, []

    def pos(n):
        if n not in at:
            at[n] = len(order)
            order.append(n)
        return at[n]

    kept = lambda ids: list(dict.fromkeys(shown[i] for i in ids))
    for i, (t, r) in enumerate(zip(tracks, people["r"])):
        artist = to.get(t[2], t[2])
        performers = kept(r[0]) if r[0] else ([artist] if r[0] == 0 else [])
        composers, arrangers = [n for n in kept(r[1]) if n == "Anonymous" or n == "Traditional" or plain(n) not in NOBODY], kept(r[4])
        none = {plain(n) for n in performers} & NOBODY
        if none:
            performers = [n for n in performers if plain(n) not in NOBODY]
            if none & TRADITIONAL and not composers:
                composers = ["Traditional"]
        before = (t[2], [names[x] for x in r[0]] if r[0] else r[0], [names[x] for x in r[1]], [names[x] for x in r[4]])
        t[2] = artist
        r[2] = r[2] if composers and not none else 0
        r[0], r[1], r[4] = 0 if performers == [artist] else performers, composers, arrangers
        if before != (t[2], r[0], r[1], r[4]):
            changed.append(i)
    # the positions: old names keep their order, new ones follow
    used = {n for r in people["r"] for k in (0, 1, 4) for n in r[k] or []}
    top = [n for n in kept(people["c"]) if n in used]
    for n in dict.fromkeys(shown):
        if n in used:
            pos(n)
    for r in people["r"]:
        for k in (0, 1, 4):
            if r[k]:
                r[k] = [pos(n) for n in r[k]]
    people["n"], people["c"] = order, [at[n] for n in top]
    # o: words of other spellings that are not in the name itself, for the search
    here, other = used | {t[2] for t in tracks}, collections.defaultdict(list)
    for x, n in sorted(to.items()):
        if n in here:
            other[n] += [w for w in plain(x).split() if w not in plain(n) and w not in other[n]]
    people["o"] = {n: " ".join(w) for n, w in sorted(other.items()) if w}
    return changed


def alike(tracks, people, to):
    """Names that differ only in accents, capitals, spaces or signs and are not in the file yet."""
    count = collections.Counter(t[2] for t, r in zip(tracks, people["r"]) if r[0] == 0)
    count.update(people["n"][x] for r in people["r"] for k in (0, 1, 4) for x in r[k] or [])
    groups = collections.defaultdict(list)
    for n in count:
        groups[plain(n).replace(" ", "")].append(n)
    return [sorted(v, key=lambda n: -count[n]) for k, v in groups.items() if len(v) > 1 and len(k) > 7 and any(" " in n for n in v)]


def main():
    if "--join" in sys.argv:
        name, *others = [x for x in sys.argv[sys.argv.index("--join") + 1:] if x != "--write"]
        data = json.loads(FILE.read_text(encoding="utf-8"))
        old = table().get(name)  # the right name stood in the list as another spelling: turn it round
        data.setdefault(name, []).extend(y for y in [old, *data.pop(old, [])] if y and y != name)
        for x in others:
            data[name].extend(y for y in [x, *data.pop(x, [])] if y != name and y not in data[name])
        FILE.write_text("{\n" + ",\n".join(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(sorted(v), ensure_ascii=False)}"
                                           for k, v in sorted(data.items())) + "\n}\n", encoding="utf-8")
        print(name, "=", ", ".join(data[name]))
        return
    to, tracks, people, composers = table(), load("tracks.json"), load("people.json"), load("composers.json")
    for v in alike(tracks, people, to):
        if len({to.get(n, n) for n in v}) > 1:
            print("look alike, not joined:", " | ".join(v))
    before = len(people["n"])
    changed = merge(tracks, people, to)
    print(f"{len(changed)} recordings change, {before - len(people['n'])} names fewer")
    for period in composers["p"]:
        for x in period[3]:
            if x[4]:
                x[4] = to.get(x[4], x[4])
                x[4] = x[4] if x[4] in people["n"] else 0
    if "--write" in sys.argv:
        save("tracks.json", tracks)
        save("people.json", people)
        save("composers.json", composers)
        print("Written. Now run: python3 tools/check.py")
    else:
        print("Nothing written. Add --write to save.")


if __name__ == "__main__":
    main()
