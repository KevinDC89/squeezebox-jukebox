#!/usr/bin/env python3
"""Where does YouTube not play a recording? Looks it up and keeps regions.json up to date (one file for all pages).

    python3 tools/regions.py --last 200     look up the last 200 rows of the page, after adding tracks
    python3 tools/regions.py ID ID          look up these tracks
    python3 tools/regions.py --gone         look for removed and private videos, 200 at a time (about 10 minutes for the Squeezebox Jukebox)

Add --write to save, and --page plucky or --page windy for another page. A rights holder chooses the countries for a whole album, so one
track per album is looked up. YouTube slows down after some 5,000 questions: keep to small numbers. Needs: pip install ytmusicapi
"""
import json, sys, time
from common import TOP, load

FILE = TOP / "regions.json"


def read():
    j = json.loads(FILE.read_text(encoding="utf-8"))
    return j["z"], {a: c for c, al, _ in j["s"] for a in al.split()}, {v: c for c, _, vs in j["s"] for v in vs.split()}


def write(zones, albums, videos):
    groups = {}
    for k, table in enumerate((albums, videos)):
        for key, countries in table.items():
            if countries:
                groups.setdefault(countries, ([], []))[k].append(key)
    rows = [[c, " ".join(sorted(a)), " ".join(sorted(v))] for c, (a, v) in sorted(groups.items(), key=lambda x: (x[0] != "*", -len(x[1][0]), x[0]))]
    FILE.write_text(json.dumps({"z": zones, "s": rows}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def where_not(yt, video, countries):
    """The countries where it does not play, "" when it plays everywhere and "*" when it plays nowhere."""
    info = yt.get_song(video).get("microformat", {}).get("microformatDataRenderer", {})
    allowed = info.get("availableCountries")
    return " ".join(sorted(countries - set(allowed))) if allowed else "*"


def gone(yt, ids):
    """Removed or private videos: one of them makes the whole question fail, so halve the group until it is found."""
    time.sleep(.15)
    try:
        yt._send_request("music/get_queue", {"videoIds": ids})
        return []
    except Exception as e:
        if not any(x in str(e) for x in ("404", "403", "400")):
            sys.exit(f"YouTube refuses: {str(e)[:120]}. Try again later.")
        if len(ids) == 1:
            return ids
        return gone(yt, ids[:len(ids) // 2]) + gone(yt, ids[len(ids) // 2:])


if __name__ == "__main__":
    from ytmusicapi import YTMusic
    yt = YTMusic()
    args = [a for a in sys.argv[1:] if a != "--write"]
    if not args:
        sys.exit(__doc__)
    zones, albums, videos = read()
    countries, tracks, album = set(zones.values()), load("tracks.json"), load("albums.json")
    page = lambda n: album["a"][album["t"][n]][1][6:] if tracks[n][5] == 1 and album["t"][n] >= 0 else ""
    if args == ["--gone"]:
        ids = list(dict.fromkeys(t[0][:11] for t in tracks if t[5] < 2))
        for k in range(0, len(ids), 200):
            for v in gone(yt, ids[k:k + 200]):
                print(v, *next(t[1:3] for t in tracks if t[0][:11] == v), sep=" | ", flush=True)
                videos[v] = "*"
    else:
        rows = range(len(tracks) - int(args[1]), len(tracks)) if args[0] == "--last" else [n for n, t in enumerate(tracks) if t[0] in args]
        done = set()
        for n in rows:
            key = page(n) or tracks[n][0][:11]
            if tracks[n][5] > 1 or key in done:
                continue
            done.add(key)
            time.sleep(.2)
            result = where_not(yt, tracks[n][0][:11], countries)
            (albums if page(n) else videos)[key] = result
            if result:
                print(tracks[n][0], tracks[n][1], tracks[n][2], "plays nowhere" if result == "*" else "not in: " + result, sep=" | ", flush=True)
        print(f"{len(done)} albums and videos looked up")
    if "--write" in sys.argv:
        write(zones, albums, videos)
        print("saved in regions.json")
