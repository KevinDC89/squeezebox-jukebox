#!/usr/bin/env python3
"""Looks up tracks before you add them.

  python3 tools/lookup.py ID_or_link ...     details from YouTube, and whether the track is already listed
  python3 tools/lookup.py --search "words"   YouTube Music search, marking what is already listed

Needs: pip install ytmusicapi
"""
import re, sys
from common import labels, load


def details(yt, video, listed, people, lab):
    for n, t in listed.get(video, []):
        r = people["r"][n]
        who = lambda x: ", ".join(people["n"][i] for i in x or []) or "-"
        print(f"LISTED  row {n}: {t[0]} | {t[1]} | performer {who(r[0]) if r[0] else t[2]} | composer {who(r[1])} | arranger {who(r[4])}"
              f" | {lab['INS'][t[3]]} | {[lab['STY'][s] for s in t[4]]} | {[lab['TYP'][f] for f in t[6]]}")
    if video in listed:
        return
    song = yt.get_song(video)
    info, extra = song.get("videoDetails", {}), song.get("microformat", {}).get("microformatDataRenderer", {})
    print(f"NEW     {video} | {info.get('title')} | {info.get('author')} | {info.get('lengthSeconds')} s"
          f" | {song.get('playabilityStatus', {}).get('status')}\n        {(extra.get('description') or '')[:300]!r}")


def main():
    from ytmusicapi import YTMusic
    yt, lab, people = YTMusic(), labels(), load("people.json")
    listed = {}  # one video can hold several pieces: VIDEO, VIDEO.2, VIDEO.3@95
    for n, t in enumerate(load("tracks.json")):
        listed.setdefault(t[0][:11] if t[5] < 2 else t[0], []).append((n, t))
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if args[0] == "--search":
        for kind in ("songs", "videos"):
            for r in yt.search(" ".join(args[1:]), filter=kind, limit=30):
                if r.get("videoId"):
                    mark = "listed" if r["videoId"] in listed else "NEW   "
                    print(mark, kind[:-1], r["videoId"], r["title"], "|", ", ".join(a["name"] for a in r["artists"]),
                          "|", (r.get("album") or {}).get("name") or "", r.get("duration") or "")
        return
    for a in args:
        found = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", a)
        details(yt, found[1] if found else a, listed, people, lab)


main()
