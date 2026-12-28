#!/usr/bin/env python3
"""Looks up tracks before you add them.

  python3 tools/lookup.py ID_or_link ...     details from YouTube, and whether the track is already listed
  python3 tools/lookup.py DEEZER_LINK        track, album, public playlist or short link: the same recordings on YouTube
  python3 tools/lookup.py --search "words"   YouTube Music search, marking what is already listed

Needs: pip install ytmusicapi
"""
import json, re, sys, urllib.request
from common import labels, load, plain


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


def deezer(yt, link, listed):
    """Reads titles from Deezer's public catalogue (no account needed) and looks for the same recording on YouTube Music."""
    get = lambda path: json.load(urllib.request.urlopen("https://api.deezer.com/" + path, timeout=30))
    found = re.search(r"deezer\.com/(?:[a-z]{2}(?:-[a-z]+)?/)?(track|album|playlist)/(\d+)", link)
    if not found:  # short link
        real = urllib.request.urlopen(urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).geturl()
        found = re.search(r"/(track|album|playlist)/(\d+)", real)
        if not found:
            print("no track, album or playlist behind", link)
            return
    kind, number = found[1], found[2]
    tracks, album = [], ""
    if kind == "track":
        tracks = [get(f"track/{number}")]
    else:
        album = get(f"{kind}/{number}").get("title", "") if kind == "album" else ""
        page = get(f"{kind}/{number}/tracks?limit=100")
        while True:
            tracks += page.get("data", [])
            if not page.get("next"):
                break
            page = get(page["next"].split("deezer.com/")[1])
    for t in tracks:
        if "title" not in t:
            print("not found on Deezer:", t.get("error"))
            continue
        artists = [a["name"] for a in t.get("contributors") or [t["artist"]]]
        print(f"DEEZER  {t['id']} | {t['title']} | {', '.join(artists)} | {(t.get('album') or {}).get('title') or album}"
              f" | {t['duration']} s | ISRC {t.get('isrc', '-')}" + (" | LISTED as Deezer track" if str(t["id"]) in listed else ""))
        words, shown = set(plain(t["title"]).split()), 0
        for r in yt.search(f"{t['artist']['name']} {t['title']}"[:180], filter="songs", limit=20):
            same = len(words & set(plain(r["title"]).split())) / max(1, len(words))
            who = set(plain(" ".join(a["name"] for a in r["artists"])).split()) & set(plain(" ".join(artists)).split())
            if same >= .6 and who and shown < 3:
                shown += 1
                gap = abs((r.get("duration_seconds") or 0) - t["duration"])
                print("   ", "listed" if r["videoId"] in listed else "NEW   ", r["videoId"], r["title"], "|", ", ".join(a["name"] for a in r["artists"]),
                      "|", (r.get("album") or {}).get("name") or "", "| same length" if gap < 3 else f"| {gap} s difference")
        if not shown:
            print("    no YouTube version found")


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
        if "deezer." in a:
            deezer(yt, a, listed)
            continue
        found = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", a)
        details(yt, found[1] if found else a, listed, people, lab)


main()
