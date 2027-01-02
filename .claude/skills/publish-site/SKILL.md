---
name: publish-site
description: Put changes to the Squeezebox Jukebox online and verify them. Use when the maintainer asks to publish, update or check the live site, or reports that it shows something old or broken.
---
# Put changes online

1. `git pull`, then `python3 tools/check.py` and `python3 tools/test_site.py`, for the other two pages with `--page plucky` or `--page windy`. After a change to a page, its labels or translations, run `python3 tools/build_all.py` first and check `--page all` as well; then `python3 tools/build_new.py` (with `--start` after new or corrected recordings) and `python3 tools/test_new.py` for the pages in `new/`. Do not continue with errors.
2. Read `git diff --stat`. Only the intended files should have changed. The JSON files are one long line, so describe their changes yourself in the commit message.
3. Commit and push to `main` when the maintainer asked for it.
4. Wait one or two minutes and open the changed page in Dutch and one other language: https://music-jukebox.gtschlckx.be/new/all/?lang=nl (joint page), `/new/squeezebox/?lang=nl`, `/new/plucky/?lang=nl` or `/new/windy/?lang=nl`. The addresses without `/new/` only forward to these. Check the number of recordings and the change itself.

**Old version still visible?** Files are cached for about 10 minutes. Add `?v=2` to the address of a file to see the current one.
**Nothing arrives at all?** Look at Actions > pages-build-deployment and at Settings > Pages (branch `main`, folder `/`).
**Undo:** `git revert COMMIT` and push. Never force-push.
**Limits:** GitHub refuses files over 100 MB; `tracks.json` is about 18 MB. GitHub Pages has a guideline of 100 GB traffic a month; a first visit downloads about 10 MB.
