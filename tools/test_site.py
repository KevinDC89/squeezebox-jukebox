#!/usr/bin/env python3
"""Opens the pages in tools/pages/, from which the site is made, in a real browser and tries every language at desktop and phone width.

  python3 tools/test_site.py            all languages
  python3 tools/test_site.py nl fr      only these
  python3 tools/test_site.py --page windy nl

Needs: pip install playwright && playwright install chromium
"""
import functools, http.server, re, sys, threading
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
from common import FOLDER, LANGS, PAGE, SETTINGS, TOP, js_list, load, plain, source
from same_names import table


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def translate_path(self, path):  # the pages in tools/pages/, at the addresses where they stood until 2 January 2027
        place = path.split("?")[0].split("#")[0].strip("/")
        return str(source(place or "all")) if place in ("", "squeezebox", "plucky", "windy") else super().translate_path(path)

    def guess_type(self, path):
        return "text/html; charset=utf-8" if str(path).endswith(".html.txt") else super().guess_type(path)


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(TOP)))
server.handle_error = lambda *a: None  # a page that is left while its data load
threading.Thread(target=server.serve_forever, daemon=True).start()
home = f"http://127.0.0.1:{server.server_port}/"
url, words = home + (FOLDER[PAGE] and FOLDER[PAGE] + "/"), SETTINGS["test"]
total, problems, INS = len(load("tracks.json")), [], js_list("INS")
SV = {"y": "YouTube", "s": "Spotify", "d": "Deezer"}
rows = load("people.json")["r"]
spelt = load("people.json").get("o", {})  # somebody with another spelling, for the search
other = next((x, n) for x, n in sorted(table().items(), key=lambda p: p[1]) if n in spelt and x.isascii() and len(x) > 12 and set(spelt[n].split()) & set(plain(x).split()))
pieces = sum(r[3] < 0 for r in rows) + len({r[3] for r in rows if r[3] >= 0})  # the list shows every piece once
listed = next(t[0] for t in load("tracks.json") if t[5] == 1 and len(t[0]) == 11)  # an album track that stands alone
digits = lambda s: "".join(c for c in s if c.isdigit())

with sync_playwright() as p:
    page = p.chromium.launch().new_page()
    page.route(lambda u: not u.startswith(home), lambda r: r.abort())  # leave the visitor counter alone
    page.on("pageerror", lambda e: problems.append(f"script error: {e}"))
    page.on("response", lambda r: problems.append(f"{r.status} {r.url}") if r.status > 399 else None)
    for lang in sys.argv[1:] or ["en"] + LANGS:
        def need(ok, what):
            if not ok: problems.append(f"{lang}: {what}")
        page.set_viewport_size({"width": 1200, "height": 900})
        page.goto(url + "?lang=" + lang)
        page.wait_for_function("document.querySelectorAll('#list li').length>5", timeout=120000)
        where = lambda: page.inner_text("#where")
        need(str(pieces) in digits(where()), "the full list does not show every piece once: " + where())
        page.click("#oncen button"); need(str(total) in digits(where()), "Show every version does not show all tracks: " + where())
        page.click("#oncen button"); need(str(pieces) in digits(where()), "Show each piece once does not work")
        page.fill("#q", words["search"]); found = where()
        need(page.locator("#list li").count(), f"searching for {words['search']} gives nothing")
        page.click("#oncen button"); need(page.locator("#list li").count() >= words["least"], f"searching for {words['search']} gives too little")
        page.click("#oncen button"); need(where() == found, "Show each piece once does not return to the search")
        page.evaluate("document.querySelector('#list [data-w]').click()"); page.wait_for_timeout(300)
        need(page.locator("#list > li").count() == page.locator(".nv").count() > 1, "no button for a recording of another piece"); page.click(".nv button >> nth=0"); need(page.locator(".nv button[data-b='2']").count() == 1, "reporting a version does not ask first"); page.click(".nv button[data-b='0']"); page.click("#all")
        page.fill("#q", "qwzxvk polka"); page.wait_for_timeout(300)
        need(page.evaluate("[...document.querySelectorAll('#miss .aw a')].filter(a=>a.checkVisibility()&&a.href.endsWith('qwzxvk%20polka')).length") == 4, "no links to search elsewhere without results")
        page.fill("#q", other[0]); need(other[1] in page.inner_text("#list"), f"searching for {other[0]} does not find {other[1]}")
        page.fill("#q", words["search"])
        page.locator("#list [data-p=m]").first.click()
        need(page.is_visible("#all"), "clicking a composer does not open the person view")
        page.click("#all"); need(where() == found, "Back to the list does not return to the search")
        page.click("#nil")
        need(str(pieces) in digits(where()) and page.is_disabled("#nil") and page.is_disabled("#none"), "Clear all at the top does not clear everything")
        page.click(words["group"])
        need(str(pieces) not in digits(where()), "a group of styles in the picture does not filter")
        page.click("#nosty"); page.select_option("#dan", "0"); page.click("#nofil"); page.click("#prevs")
        need(page.input_value("#dan") == "0", "Previous search does not restore the filter")
        page.click("#svc [data-s=d]"); link = page.locator("#list li a[target]").first
        need("deezer.com/search/" in link.get_attribute("href") or "deezer.com/track/" in link.get_attribute("href"), "a title does not open on Deezer")
        page.click("#svc [data-s=m]"); links = page.locator("#list li a[target]").evaluate_all("l=>l.map(a=>a.href)")
        need(all(re.match(r"https://(music|www)\.youtube\.com/|https://open\.spotify|https://www\.deezer", x) for x in links) and any("//music.youtube.com/watch?v=" in x for x in links), "album tracks do not open in YT Music")
        page.click("#svc [data-s=y]")
        need("youtube.com/watch" in link.get_attribute("href") or "track/" in link.get_attribute("href"), "a title does not open on YouTube again")
        page.click("#none")
        page.fill("#danq", "polk"); page.press("#danq", "Enter")
        need(page.input_value("#dan") == "2", "typing a dance does not choose it")
        page.fill("#comq", words["composer"]); need(page.locator("#coml li").count() > 0, "no suggestions for a composer")
        page.press("#comq", "Escape"); page.click("#none")
        page.select_option("#com", "Johann Sebastian Bach"); page.wait_for_selector("#clk a")
        page.click("#list .shb >> nth=0"); page.wait_for_selector("#list .shp"); sheets = page.locator("#list .shl a").evaluate_all("l=>l.map(a=>a.href)")
        need("Bach" in page.input_value("#list .shp input") and any("imslp.org" in u for u in sheets) and len(sheets) >= 4, f"sheet music: {sheets}"); page.click("#list .shb >> nth=0")
        bach = page.locator("#clk a").evaluate_all("l=>l.map(a=>a.href)"); wiki = {"br": "pt", "tw": "zh"}.get(lang, lang)
        need(len(bach) > 4 and f"//{wiki}.wikipedia.org/" in bach[0] and bach[1].endswith("Category:Bach%2C_Johann_Sebastian") and any("doi.org/10.1093/gmo" in x for x in bach), f"the links for Bach are wrong: {bach}")
        need(page.locator("#msl li").count() > 11, "the list of other music sites is missing")
        page.click("#none"); page.click("#toalbums"); page.wait_for_selector("#aout [data-aw]")
        need(page.locator("#aout li").count() == 200, "the page of albums does not show 200 albums")
        title = page.locator("#aout [data-aw]").first.text_content(); page.locator("#aout [data-aw]").first.click()
        need(page.locator("#list li").count() > 9 and title in page.text_content("#where"), "an album does not show its recordings")
        album = {k: page.locator(f"#svc a[data-s={k}]").get_attribute("href") for k in "ymsd"}
        need(re.search(r"music\.youtube\.com/(browse/MPRE|search\?q=)", album["m"]), "YT Music does not open the whole album")
        for site, mark in (("y", "search_query="), ("s", "/search/"), ("d", "/search/")):  # the apps read what stands last as the search text
            last = unquote(album[site].rsplit(mark)[-1])
            need(not set("/&") & set(last) and re.findall(r"\w+", title)[0] in last, f"{SV[site]} does not search for the album title")
        page.click("#all"); need(page.is_visible("#albums"), "no way back to the albums"); page.click(".aback")
        for by, role, key in (("l", "a", lambda x: x), ("g", "g", lambda x: x.split(" ")[-1])):  # by album, and by surname of the arranger
            page.select_option("#ord", by)
            names = page.evaluate("p=>[...document.querySelectorAll('#list li')].map(l=>l.querySelector(`[data-p=${p}]`)?.textContent||'')", role)
            order = [key(plain(x)) for x in names]
            need(len(names) > 9 and all(names) and order == sorted(order), f"sorting by {'album' if by == 'l' else 'arranger'} does not work: {names[:4]}")
        page.select_option("#ord", "")
        page.fill("#sugl", "https://youtu.be/" + listed); page.click("#sugb"); page.wait_for_selector("#sugs .rec li")
        need(page.locator("#sugs .rec dl").count() == 1, "a link that is listed already does not show its record")
        page.locator("#sugs .rec [data-p]").first.click()
        need(page.is_visible("#all"), "a name in that record does not open the person view"); page.click("#all")
        page.fill("#sugl", "https://example.com/x\nhttps://youtu.be/ZZZZZZZZZZZ"); page.click("#sugb")
        page.wait_for_function("!document.querySelector('#sugb').disabled")  # the test blocks other servers, so nothing is sent
        need(page.locator("#sugs p.bad").count() == 2, "a wrong link or a failed suggestion gives no message")
        links = page.locator(".sib a").evaluate_all("l=>l.map(a=>a.href)")
        need(len(links) == 3 and all(x.startswith(home) and x.endswith("?lang=" + lang) for x in links), f"the links to the other jukeboxes are wrong: {links}")
        if PAGE:
            page.click("#tonames"); page.wait_for_selector("#nlist section")
            need((page.locator("#nlist section").count(), page.locator("#nreg tr").count()) == (words["names"], words["regions"]), "the names page is not complete")
            page.locator("#nlist section:nth-child(3) button").first.click()
            need(page.locator("#list li").count() > 5, "a name on the names page finds nothing"); page.click("#none")
        if PAGE == "all":
            seen = []
            for family, name in (("b0", ("Accordion", "Bandoneon", "Bayan")), ("b1", ("Harp",)), ("b2", ("Clarinet",))):  # a family, and then one instrument of it
                page.select_option("#ins", family); seen.append(int(digits(where().split(":")[-1])[-6:]))
                page.select_option("#ins", str(INS.index(name[0]))); need(page.locator("#list li").count() == 50, f"no recordings for {name[0]}")
            need(len(set(seen)) == 3, "the three families do not give three different lists"); page.click("#none")
            page.fill("#q", words["search"]); page.press("#q", "Enter")
            need(page.evaluate("document.activeElement.id") == "where", "Enter does not go to the results"); page.click("#none")
        if PAGE == "windy":
            page.select_option("#ins", "18")
            need(page.input_value("#im") == "18" and page.locator("#art path").count() > 5, "the picture does not follow the instrument filter")
            page.click("#imn"); page.click("#imh"); need(page.input_value("#ins") == "19", "Hear this instrument does not set the filter")
            page.click("#none")
        for button, back, content in (("#tonames", "#names .go.back", "#nlist section"), ("#tocomp", ".cback", "#cout li"),
                                      ("#toforms", ".fback", "#fout li"), ("#toterms", ".tback", "#tout li"),
                                      ("#topieces", ".pback", "#pout li small")):
            page.click(button); page.wait_for_selector(content)
            for width in (1200, 360):
                page.set_viewport_size({"width": width, "height": 800})
                need(page.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"{button} is too wide at {width}px")
            page.set_viewport_size({"width": 1200, "height": 900}); page.click(back)
        order = lambda: page.locator("#list [data-x]").evaluate_all("l=>l.map(b=>b.dataset.x).join()")
        normal = order(); page.click("#mix"); once = order(); page.click("#mix"); twice = order()
        need(len({normal, once, twice}) == 3, "Shuffle does not give a new order each time"); page.click("#unmix")
        need(order() == normal and not page.is_visible("#unmix"), "Stop shuffle does not bring the normal order back")
        page.click("#lot"); fifty = lambda: page.locator("#list [data-x]").evaluate_all("l=>l.map(b=>b.dataset.x).join()")
        first = fifty(); need(first.count(",") == 49 and page.is_disabled("#next"), "the button for random tracks does not give exactly fifty")
        need(page.get_attribute("#play", "href").split("&")[0].count(",") == 49, "the fifty random tracks do not all fit in one YouTube list")
        page.locator("#list [data-p=f]").first.click(); page.click("#all"); need(fifty() == first, "Back does not return to the fifty random tracks")
        page.click("#mix"); need(fifty() != first and fifty().count(",") == 49, "Another 50 does not deal new tracks"); page.click("#none")
        need(str(pieces) in digits(where()), "Clear everything does not end the random tracks")
        page.click("#piec2"); page.click("[data-po=cs]"); page.fill("#pq", words["piece"])
        n = digits(page.locator("#pout li > span:last-child").first.inner_text()); page.locator("#pout [data-pw]").first.click()
        need(n in digits(where()), "a piece on the page of often recorded pieces does not show its versions: " + where())
        page.click("#all"); need(page.input_value("#pq") == words["piece"] and page.is_visible("#pieces"), "Back does not return to the pieces")
        page.click(".pback")
        page.set_viewport_size({"width": 360, "height": 800})
        need(page.evaluate("document.documentElement.scrollWidth<=innerWidth"), "home is too wide at 360px")
        print(lang, "|", page.title(), "|", where())

    # The language goes along to the other jukeboxes, whatever happens: a click before the page is ready, a language file that does not
    # load, a new choice followed by the back button. The browser itself is English here.
    waiting = []
    for k, case in enumerate(("a click at once", "a language file that fails", "back after a new choice")):
        tab = p.chromium.launch().new_context(locale="en-GB").new_page()
        tab.route(lambda u: not u.startswith(home), lambda r: r.abort())
        if k == 1: tab.route(url + "lang/nl.json*", lambda r: r.abort())
        if k == 0: tab.route(url + "lang/nl.json*", lambda r: waiting.append(r))  # no answer until the click
        tab.goto(url + "?lang=nl", wait_until="domcontentloaded")
        if k: tab.wait_for_function("document.querySelectorAll('#list li').length>5", timeout=120000)
        tab.locator(".sib a").nth(k).click(); tab.wait_for_url(lambda u: u.split("?")[0] != url, wait_until="domcontentloaded")
        while waiting: waiting.pop().abort()
        nl = "document.documentElement.lang=='nl'&&document.querySelector('#lang').value=='nl'"
        try:
            tab.wait_for_function(nl, timeout=30000)
            if k == 2:
                tab.select_option("#lang", "fr"); tab.wait_for_function(nl.replace("nl", "fr")); tab.go_back(wait_until="domcontentloaded")
                tab.wait_for_function(nl.replace("nl", "fr"), timeout=30000)
                if not all(x.endswith("?lang=fr") for x in tab.locator(".sib a").evaluate_all("l=>l.map(a=>a.href)")): raise Exception
        except Exception:
            problems.append(f"the language is lost between two pages: {case}, {tab.url}")
        tab.context.browser.close()

for x in problems: print("PROBLEM:", x)
print("all fine" if not problems else f"{len(problems)} problems")
sys.exit(bool(problems))
