# Data formats

The pages in `squeezebox/`, `plucky/` and `windy/` use the same formats. The joint page in the root has no data of its own. "Accordion not confirmed" (instrument 8) exists only on the Squeezebox Jukebox; on the other pages 8 is an ordinary instrument.

All JSON is written without spaces to keep the download small. Use the scripts in `tools/`, which keep it that way.

## tracks.json

One row per track: `[id, title, artist, instrument, [styles], kind, [forms]]`

| Column | Meaning |
|---|---|
| id | YouTube video id (11 characters), Spotify track id (22 characters) or Deezer track id (digits). A video with several pieces has one row per piece: `VIDEO`, `VIDEO.2`, `VIDEO.3@95`. The number after the dot is the piece, the number after `@` the start in seconds; a first piece that starts late is `VIDEO.1@40` |
| title | as published, never translated |
| artist | artist of the release, or the channel name for videos |
| instrument | position in `INS` in the page (`tools/pages/`); 8 = "Accordion not confirmed" |
| styles | positions in `STY` |
| kind | 0 YouTube video, 1 YouTube album track, 2 Spotify only, 3 Deezer only. YouTube comes first: use 2 or 3 only when there is no YouTube version |
| forms | positions in `TYP` (all `DAN` groups joined); a specific form is stored together with its general form (`KID`) |

## people.json

| Key | Meaning |
|---|---|
| `n` | all names of people and groups |
| `w` | titles of pieces that link "other versions"; the search reads them too |
| `r` | one row per track, in the same order as `tracks.json` |
| `c` | positions in `n` of the composers in the Composer menu |
| `o` | words of other spellings, for the search only: `{name: "words"}`; made by `tools/same_names.py` |
| `v` | forms of pieces that were recast: `{row number: [[forms of this version], [original forms]]}` |

A row in `r`: `[performers, composers, likely, piece, arrangers, arrangement]`

- performers, composers, arrangers: positions in `n`. Performers is `0` when they equal the artist in `tracks.json`, and `[]` when they are unknown, for example on the channel of a publisher.
- likely: 1 when the composer was taken over from recordings with the same title.
- piece: position in `w`, or -1. Tracks with the same number are each other's "other versions". They also feed the page "Often recorded pieces", so link only recordings of the same piece: two themes from one game or two songs from one film are different pieces.
- arrangement: 1 when the track is an arrangement, even if the arranger is unknown.

Every person has one spelling. `tools/data/same_names.json` lists the other spellings, `{"name as shown": ["other spelling", ...]}`, one file for the three pages. `add_tracks.py` and `edit_track.py` change a known other spelling by themselves, and `check.py` reports one that got in.

A few titles occur more than once in `w`, for different pieces with the same name; the tools then ask for the id of a track that is already linked. A new piece with a common title gets the composer behind it, such as `Romance (Franck Angelis)`, so that it is not mixed up with another piece.

## composers.json

- `p`: periods `[code, name, years, [[name, born, died, flag, name in people.json]]]`. Born or died can be a number or empty; died `-1` = "b." with only a birth year. Flag `"1"` shows a question mark (dates or person uncertain); `"c"` marks approximate years and is not shown. The last value is 0 when there are no recordings.
- `w`: works `[period code, title, date, type, place, composer, origin]` with type H manuscript, D print, T treatise, A anonymous repertoire, V collection.

## albums.json

`{"a": [[title, page, year]], "t": [number, ...]}`. `t` has one number for every row of `tracks.json`, in the same order: the position of the album in `a`, or -1. `page` is the address of the album on YouTube Music (`https://music.youtube.com/browse/PAGE`) or an empty text, `year` a text such as `"2013"` or empty. The same title can occur more than once, for different albums. Album titles come from YouTube Music; tracks that are only on Spotify have a title without a page.

## regions.json

One file in the root, for all pages: `{"z": {time zone: country}, "s": [[countries, albums, videos], ...]}`. `z` tells the country from the time zone of a visitor's device. A row of `s` names the countries (two letters, separated by spaces; `"*"` = nowhere any more) where YouTube does not play these albums (their page in `albums.json` without `MPREb_`) and single videos. Only the 123 countries of `z` are looked at. What is not listed plays everywhere, or was not looked up. Made with `tools/regions.py`.

## links.json

One object: `{name: [same, titles, imslp, more]}`; `more` may be left out. The name is written as in `composers.json` or `people.json`.

- `same`: Wikipedia languages, separated by spaces, whose article has exactly this name as its title: `"en nl de fr"`.
- `titles`: other titles by language: `{"ru": "Бах, Иоганн Себастьян"}`. Languages: en, nl, de, fr, es, it, pt, ru, zh, ja, ko.
- `imslp`: the name of the IMSLP category, such as `"Bach, Johann Sebastian"`, or 0.
- `more`: page numbers on other music sites, by the letter used in `MORE` in the page (`tools/pages/`): `{"g": "45192", "t": "26"}`. g Grove, m MGG, c ChoralWiki, l LiederNet, b BRAHMS (IRCAM), t Todotango, a Dicionário Cravo Albin, s The Session, h Swedish Musical Heritage. Only for people without a Wikipedia page: o own website (full address), d Discogs, i MusicBrainz.

A composer who is not in the file gets a search on Wikipedia and Discogs.

The same file is used on the three pages. Sources: Wikidata and Wikipedia (CC0 data) and the sitemap of IMSLP.

## forms.json

One row per dance or form: `[name, other names, kind, region, metre, explanation, position in TYP or -1, {language: Wikipedia title}]`, with kind d dance, s song, f form, g genre. Name, region and explanation are translated through `lang/*.json`. A form that exists here must also be in `XPL` in the page (`tools/pages/`) to be clickable under a track. The last column gives the title of the Wikipedia article per language (`br` uses `pt`, `tw` uses `zh`); check that an article is about the music and not about something else with the same name. Without an article in the page language, the page links to English, or else to the first language listed.

## terms.json

One row per term: `[term, abbreviation or sign, group, beats per minute, explanation, 1 if the term itself is translated]`. Groups: t tempo, c changes of tempo, d loudness, a articulation, m character, o ornaments, b on accordion and harmonica, r repeats and route, w small words. Explanations are translated through `lang/*.json`; Italian terms stay as they are. The table with French, German and Russian terms is `OT` in the page (`tools/pages/`).

## lang/xx.json

`{English text: translation}` for `nl fr de it es pt br ru zh tw ja ko`. `br` is Brazilian Portuguese, `tw` Traditional Chinese. Missing keys show the English text.

- `{n}`, `{x}` and similar are filled in by the page. `<s>...</s>` in the Play button is hidden on phones.
- `<0>...</0>` marks the first child element, `<1>` the second, and so on. `<0/>` keeps its English content.

## lang/search.json

Generated: `[word, [styles], [forms], [composers]]`. Instrument names in other languages are in `NAMES` in the page (`tools/pages/`); composer names in other scripts in `tools/data/composer-names.txt`.
