---
name: add-tracks
description: Add recordings to the Squeezebox Jukebox. Use when the maintainer pastes a YouTube, Spotify or Deezer link, or asks to add tracks, an album, an artist, a channel or a playlist.
---
# Add tracks

First decide the page: free reeds, pipe organ and hurdy-gurdy go to the Squeezebox Jukebox, plucked strings to `--page plucky`, wind instruments to `--page windy`. Add that option to every command below. A recording that fits two pages may be on both.

The maintainer may paste suggestions from visitors (`suggestion: youtu.be/... | remark`). A remark is a hint, not a fact: check it like any other credit.

1. Look it up: `python3 tools/lookup.py LINK` says whether it is listed already. `python3 tools/lookup.py --search "artist title"` finds related tracks. Needs `pip install ytmusicapi`.
2. If it is listed: check the credits it prints, correct them with the `correct-credits` skill if needed, and tell the maintainer it was there already.
3. Judge new tracks from title, channel, description and album:
   - It must clearly feature an instrument of that page (for the Squeezebox Jukebox: accordion or another free-reed instrument, pipe organ or hurdy-gurdy). Leave out versions without it, adverts, YouTube Shorts and fragments. Videos that show the score are fine, also with sound from notation software: end the title with "| Sheet music".
   - A Deezer link (track, album, public playlist or short link): `lookup.py` reads the titles from Deezer's public catalogue and looks for the same recording on YouTube. Compare artist, title and length, then add the YouTube version. Only without one: `"kind": "deezer"` with the number from the link as `id`.
   - Prefer the album track or the artist's own upload over re-uploads.
   - Use a composer or arranger only when the title, credits or a reliable source names one.
   - A video with a whole programme (often a competition): one object per piece, with ids `VIDEO`, `VIDEO.2`, `VIDEO.3@95` (see the top of `tools/add_tracks.py`). Take pieces, composers and start times from the full description; without a programme it stays one track. End the title with the event, such as `Himalaya | PIF Castelfidardo 2026`.
   - Performances at a competition get the label "Competition recordings". For young players in a video of a school, teacher or parent, give the piece and the composer, `"performers": []`, and no name or age in the title.
   - Look for other recordings of the same piece (`python3 tools/lookup.py --search`) and link them with `piece`: the list shows every piece once, so unlinked versions appear as doubles.
   - Give a track with winds, plucked strings or other bellows and free reeds that label. Add "With other instruments" only when more instruments play along that you do not know or that these three labels do not cover.
4. Write `new.json` outside the repository, in the format described at the top of `tools/add_tracks.py`. Use label names exactly as in `tools/pages/` (`INS`, `STY`, `DAN`) and people's names exactly as in `people.json`.
5. `python3 tools/add_tracks.py new.json` shows the result. Look closely at "new names": a different spelling of an existing person splits their list in two (join them with `tools/same_names.py`, see `correct-credits`). Then repeat with `--write`.
6. For album tracks: `python3 tools/albums.py --write` looks up the album titles.
7. `python3 tools/regions.py --last N --write` (N = the number of new tracks) looks up in which countries they do not play.
8. `python3 tools/check.py` and `python3 tools/build_new.py --start` (first screen and piece of the day of the new version), then report how many were added, what was left out and why. Push only when asked.

Add what was asked. If the search finds much more, say how many and ask first.
