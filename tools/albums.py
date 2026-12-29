#!/usr/bin/env python3
"""Adds the album titles of album tracks that have none yet to albums.json.

  python3 tools/albums.py                        shows how many are missing
  python3 tools/albums.py --write                looks them up on YouTube Music, 100 at a time, and saves
  python3 tools/albums.py --page plucky --write  for a sister page

albums.json belongs to tracks.json row by row, see docs/data-format.md. Needs: pip install ytmusicapi
"""
import json, sys, time
from common import load, save

KIND, ALBUM = 5, 1


def lookup(ids):
    """{video: [album, page, year]} for at most 100 videos"""
    from ytmusicapi import YTMusic
    out = {}
    try:
        answer = YTMusic()._send_request("music/get_queue", {"videoIds": ids})
    except Exception as error:
        if "404" not in str(error):
            raise
        if len(ids) == 1:  # this video is gone
            return out
        time.sleep(1)  # one video that is gone spoils the whole group: halve it
        return {**lookup(ids[:len(ids) // 2]), **lookup(ids[len(ids) // 2:])}
    for data in answer.get("queueDatas", []):
        c = data.get("content", {})
        v = (c.get("playlistPanelVideoRenderer") or c.get("playlistPanelVideoWrapperRenderer", {})
             .get("primaryRenderer", {}).get("playlistPanelVideoRenderer") or {})
        runs = v.get("longBylineText", {}).get("runs", [])
        year = runs[-1]["text"] if runs and runs[-1]["text"].isdigit() else ""
        for run in runs:
            page = run.get("navigationEndpoint", {}).get("browseEndpoint", {}).get("browseId", "")
            if page.startswith("MPRE"):
                out[v.get("videoId")] = [run["text"], page, year]
    return out


def main():
    tracks, albums = load("tracks.json"), load("albums.json")
    rows, at = albums["t"], {a[1]: i for i, a in enumerate(albums["a"]) if a[1]}
    todo = [n for n, t in enumerate(tracks) if t[KIND] == ALBUM and rows[n] < 0]
    print(f"{len(todo):,} album tracks without an album title")
    if "--write" not in sys.argv or not todo:
        return
    for k in range(0, len(todo), 100):
        part = todo[k:k + 100]
        found = lookup([tracks[n][0][:11] for n in part])
        for n in part:
            album = found.get(tracks[n][0][:11])
            if album:
                if album[1] not in at:
                    at[album[1]] = len(albums["a"])
                    albums["a"].append(album)
                rows[n] = at[album[1]]
        time.sleep(1)
    save("albums.json", albums)
    print(f"found {sum(rows[n] >= 0 for n in todo):,}")


main()
