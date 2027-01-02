---
name: translate
description: Change or add text and translations of the Squeezebox Jukebox. Use when a text on the page changes, a translation is wrong, a label is renamed in one language, or a new language is added.
---
# Texts and translations

The three pages (`squeezebox/`, `plucky/`, `windy/`) each have their own `lang/`. Most texts are shared: change them in all three, then run `python3 tools/build_all.py` for the joint page in the root (never edit that `lang/` by hand; its own texts are in `tools/data/all-texts.json`). The tools take `--page plucky` or `--page windy`. Texts that stand only in the pages on the site are in `tools/new/texts.json`.

**Better wording in one language:** find the key in `lang/xx.json` and change only the value. For Simplified Chinese (`zh`), also run `python3 tools/build_tw.py`.

**New or changed English text:** edit the three pages in `tools/pages/`, then add or rename the same key in all files in `lang/` and translate it. Text in the HTML is found automatically; text in JavaScript needs `T('...')` with a literal string. Rules for `{n}` and `<0>` are in `docs/data-format.md`.

**Label on a fold:** the value of the group name, for example `"Nordic & Alpine"`. Long labels get smaller letters by themselves; look at the result on phone width.

**New style, form or instrument:** add it at the end of its list in `tools/pages/` (see `CLAUDE.md`), then translate it everywhere.

**New language:** copy the keys of `lang/nl.json` and translate all of them. Add the code to `LANGS` in `tools/pages/`, to `HM` (which column of the instrument names comes first; add a column to `D`, `L` and `C` if the language is not there yet), to the language detection in `first()`, and to `LANGS` in `tools/common.py`. Mention it in `README.md`.

Afterwards always:

    python3 tools/build_search.py
    python3 tools/check.py
    python3 tools/test_site.py
    python3 tools/build_new.py
    python3 tools/test_new.py

Use the usual musical terms of the language, not word-for-word translations, and tell the maintainer which translations no native speaker has checked.
