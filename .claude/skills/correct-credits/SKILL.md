---
name: correct-credits
description: Correct or remove tracks in the Squeezebox Jukebox. Use for a wrong or missing performer, composer, arranger, instrument, style or form, for wrong "other versions", for one person under two spellings, or when a track must go.
---
# Correct tracks

The commands work on the Squeezebox Jukebox. For a sister page add `--page plucky` or `--page windy`. A wrong composer or name can be on more than one page: check all three.

- One track: `python3 tools/edit_track.py ID` shows it. Add options to change it, such as `--composers "Franck Angelis"`, and `--write` to save. Lists replace the old value completely; separate values with `;`.
- One person under two spellings: `python3 tools/same_names.py --join "Right name" "Other name"`, then `python3 tools/same_names.py --write` for each page (`--page plucky`, `--page windy`). First make sure it is one person: look at instrument, album and fellow players of both. Without options the tool lists names that look alike.
- Many tracks: write a small script with the helpers in `tools/common.py`. Change `tracks.json` and `people.json` by the same row number, print every change first, and read that list before writing. Titles mislead: "Angelis" also matches "Vangelis" and "Missa de Angelis".
- Other versions: tracks share a `piece`. Only link the same piece by the same composer, not just the same title.
- A report from a visitor (`not this piece: LINK`, with the id, the title and the name of the piece): it is a hint, not a fact. Compare both, then `--piece ""` takes the recording out of the group, or `--piece` with the id of a recording of the right piece moves it there.
- Recast pieces (La paloma as a tango): put the form of this version in the track and both in `v` in `people.json`, see `docs/data-format.md`.
- "Video unavailable": `python3 tools/regions.py ID` tells whether YouTube blocks it in some countries or everywhere. Add `--write` to save that; the page then opens a search for visitors in those countries. Withdrawn everywhere: look for the same recording on another release first.
- Removing: `python3 tools/edit_track.py ID --remove --write`. It keeps both files and `v` in step. Never delete rows by hand, and confirm the list with the maintainer first.

Finish with `python3 tools/check.py` and `python3 tools/build_new.py --start`.
