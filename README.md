# The Squeezebox Jukebox

A free, searchable collection of 229,300 links to recordings of accordion, bandoneon, bayan, melodeon, concertina, sanfona, harmonica, melodica, harmonium, sheng and khaen, with pipe organ and hurdy-gurdy.

Two sister pages use the same script, with their own data, texts and picture:

- [The Plucky Jukebox](https://music-jukebox.gtschlckx.be/plucky/): 42,217 recordings of guitar, lute, theorbo, mandolin, banjo, harp, harpsichord, oud, kora, sitar, pipa, koto and other plucked strings.
- [The Windy Jukebox](https://music-jukebox.gtschlckx.be/windy/): 68,715 recordings of clarinet, oboe, flute, recorder, bassoon, saxophone, trumpet, trombone, horn, bagpipes, duduk, shakuhachi and other wind instruments.

The site is static: no server and no build step. A self-hosted [GoatCounter](https://www.goatcounter.com) counts visits. The music itself stays on YouTube, Spotify or Deezer.

## Languages

Add `?lang=` to the address of any of the three pages to link to one language: `en`, `nl`, `fr`, `de`, `it`, `es`, `pt`, `br`, `ru`, `zh`, `tw`, `ja`, `ko`.

## How it is made

`index.html` is the whole page: no framework and no build step. The data is in JSON files beside it.

| File | Contents |
|---|---|
| `index.html` | page, styles and script |
| `tracks.json`, `people.json` | the recordings and their performers, composers and arrangers |
| `composers.json`, `forms.json`, `terms.json` | composers by period, dances and forms, tempo and playing terms |
| `albums.json` | Album titles, in the order of `tracks.json` |
| `links.json` | Pages about composers on Wikipedia, IMSLP and other music sites |
| `lang/` | translations and the multilingual search words |
| `plucky/`, `windy/` | the two sister pages, with the same files |
| `fonts/` | Figtree, Oleo Script, IM Fell Double Pica and Sansita Swashed (SIL Open Font License) |
| `tools/` | scripts to add tracks, correct credits, rebuild search words and check everything |
| `docs/data-format.md` | what every column means |
| `CLAUDE.md`, `.claude/skills/` | working instructions for Claude Code |

## Keeping it up to date

    python3 tools/lookup.py LINK              is this track listed already?
    python3 tools/add_tracks.py new.json      add tracks (add --write to save)
    python3 tools/edit_track.py ID            show or correct one track
    python3 tools/check.py                    check data and translations
    python3 tools/test_site.py                try the site in a browser

Add `--page plucky` or `--page windy` to any of these to work on a sister page.

A push to `main` is live on GitHub Pages within a few minutes. To run the site on your own computer: `python3 -m http.server`, then open http://localhost:8000.

Found a mistake or a missing recording? Open an issue with the link.

## Licence

Copyright © 2026 KevinDC89

- **Code:** [GNU GPL, version 3 or later](LICENSE). This covers the styles and script in the three `index.html` files and everything in `tools/` except `tools/data/`. It comes without any warranty.
- **Data and texts:** [Creative Commons Attribution-ShareAlike 4.0 International](LICENSE-DATA) (CC BY-SA 4.0). This covers the selection and labelling of the recordings, the explanations, the translations, the documentation, the pictures, `tools/data/`, all JSON files, and the texts and lists in the `index.html` files. Please credit "The Squeezebox Jukebox by KevinDC89" with a link to this page, and say what you changed.
- **Fonts:** the four typefaces keep their own SIL Open Font License; see `fonts/`.

The music and videos behind the links, and the titles and names as such, belong to their owners. These licences give no rights to them.
