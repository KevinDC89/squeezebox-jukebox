#!/usr/bin/env python3
"""Tries the four pages of the site (new/) and the forwarding of old addresses in a real browser: player, saving, links, back button, filters, languages.

  python3 tools/test_new.py            needs playwright; YouTube itself is replaced by a stand-in
"""
import functools, http.server, sys, threading
from playwright.sync_api import sync_playwright
from common import TOP

quiet = type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(quiet, directory=str(TOP)))
srv.handle_error = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_port}/"
MOCK = """window.YT={Player:function(id,o){window.LOG=[['new',o.videoId,o.host]];window.EV=o.events;let s=1;this.loadVideoById=v=>LOG.push(['load',v.videoId]);this.playVideo=()=>{s=1;LOG.push(['play'])};this.pauseVideo=()=>{s=2;LOG.push(['pause'])};this.stopVideo=()=>LOG.push(['stop']);this.getPlayerState=()=>s;setTimeout(()=>o.events.onReady(),50)}};onYouTubeIframeAPIReady()"""
READY = "document.querySelector('#com').options.length>50&&!document.querySelector('#p50').hidden"
bad = []

with sync_playwright() as p:
    b = p.chromium.launch()

    def visit(url, w=390, h=844):
        x = b.new_context(viewport={"width": w, "height": h}).new_page()
        x.errors = []
        x.on("pageerror", lambda e: x.errors.append(str(e)[:200]))
        x.route(lambda u: not u.startswith(BASE), lambda r: r.fulfill(body=MOCK, content_type="text/javascript") if "iframe_api" in r.request.url else r.abort())
        x.goto(BASE + url)
        x.wait_for_function(READY, timeout=120000)
        x.wait_for_timeout(1500)
        return x

    for name in sys.argv[1:] or ["all", "squeezebox", "plucky", "windy"]:
        def need(ok, what):
            if not ok:
                bad.append(f"{name}: {what}")
                print("WRONG", name, what)

        x = visit(f"new/{name}/?lang=en")
        where = lambda: x.inner_text("#where")
        rows = lambda: x.locator("#list > li").count()
        again = lambda: (x.reload(), x.wait_for_function(READY, timeout=120000), x.wait_for_timeout(1500))
        total = where()
        need(rows() == 50, "no fifty recordings at the start")
        x.click("#list .pb >> nth=0"); x.wait_for_timeout(300)
        need(x.evaluate("LOG[0][2]").endswith("nocookie.com") and x.is_visible("#pl"), "the video does not play in the page")
        x.evaluate("EV.onStateChange({data:0})"); need(x.evaluate("LOG.at(-1)[0]") == "load", "no next video at the end")
        x.click("#ppl"); need(x.evaluate("LOG.at(-1)[0]") == "pause", "pause")
        x.evaluate("EV.onError({data:150})"); need(x.is_visible("#pno a"), "no message for a video that does not play here")
        x.click("#pnx"); need(x.is_hidden("#pno"), "the message stays")
        n = x.evaluate("LOG.length"); x.evaluate("EV.onError({data:150});EV.onError({data:150})"); x.wait_for_timeout(6500)
        need(x.evaluate("LOG.length") == n and x.is_visible("#pno a"), "runs on through the list when nothing plays"); x.click("#pnx")
        x.set_viewport_size({"width": 1280, "height": 800}); x.wait_for_timeout(300); need(x.evaluate("document.querySelector('#pv').offsetWidth") > 450 and x.evaluate("document.documentElement.scrollWidth<=innerWidth"), "the video is narrow on a tablet"); x.set_viewport_size({"width": 390, "height": 844}); x.wait_for_timeout(300)
        x.click("#psv"); x.click("#pmin"); need(x.evaluate("document.querySelector('#pv').offsetWidth>=200&&document.querySelector('#pv').offsetHeight>=200"), "the small video is under 200 by 200")
        x.click("#pstop"); need(x.is_hidden("#pl"), "stop")
        x.click("#list .hb >> nth=0"); x.click(".dock [data-w=saved]"); x.wait_for_timeout(200); need(rows() == 2, "saved: " + where())
        again(); need(rows() == 2, "saved is gone after a reload")
        x.click(".dock [data-w=search]"); x.evaluate("document.querySelector('#list [data-w]')?.click()"); x.wait_for_timeout(400)
        if x.locator(".nv").count(): x.click(".nv button >> nth=0"); need(x.locator(".nv button[data-b='2']").count() == 1, "reporting a version does not ask first"); x.click(".nv button[data-b='0']")
        else: need(False, "no button for a recording of another piece")
        x.click("#list .shb >> nth=0"); x.wait_for_selector("#list .shp"); x.fill("#list .shp input", "qwzxvk polka")
        need(x.evaluate("[...document.querySelectorAll('#list .shl a')].filter(a=>/qwzxvk(%20|\\+)polka$/.test(a.href)).length") >= 4, "the sheet music links do not follow the search words"); x.click("#list .shb >> nth=0"); need(not x.locator("#list .shp").count(), "sheet music does not close")
        x.click("#all"); x.fill("#q", "qwzxvk polka"); x.wait_for_timeout(700)
        need(x.evaluate("[...document.querySelectorAll('#miss .aw a')].filter(a=>a.checkVisibility()&&a.href.endsWith('qwzxvk%20polka')).length") == 4, "no links to search elsewhere without results")
        x.fill("#q", "bach"); x.wait_for_timeout(700); x.keyboard.press("Escape")
        x.click("#fo"); x.click('#grps [data-s="0"]'); x.click("#grps [data-v] >> nth=2"); x.click("#mixf [data-l='2']"); need(x.locator("#altf .aa:visible").count() == 4, "And/Or per filter"); x.click("#mixf [data-l='0']"); x.click("#fx")
        w, u = where(), x.url
        again(); need(where() == w, f"search after a reload: {w} / {where()}")
        x.click("#list .by .fm >> nth=0"); x.wait_for_timeout(300); need(where() != w, "click on a name"); x.go_back(); x.wait_for_timeout(500); need(where() == w, f"back button: {w} / {where()}")
        y = visit(u.replace(BASE, "")); need(y.inner_text("#where") == w, "the link does not open the same list"); y.close()
        x.click("#none"); x.wait_for_timeout(300); need(where() == total, "clear all")
        x.click("#lot"); x.wait_for_timeout(700); w = where(); need(rows() >= 48, "fifty at random")
        n = x.evaluate("new Set([...document.querySelectorAll('#list li')].map(l=>l.querySelector('[data-p=f]')?.textContent)).size"); need(n >= 45, f"only {n} performers in fifty at random")
        again(); need(where() == w, "the random list has no link")
        x.click("#wow"); x.wait_for_timeout(500); need(rows() > 0, "surprise me"); x.click("#none"); x.wait_for_timeout(300)
        x.click("#mix"); x.wait_for_timeout(700); need(rows() == 50, "shuffle"); x.click("#unmix"); x.wait_for_timeout(300)
        x.click("#dayc"); x.wait_for_timeout(400); need(x.is_visible("#cmp") and x.locator(".duel button").count() == 2, "piece of the day")
        x.click(".duel button >> nth=1"); x.wait_for_timeout(300); need(x.is_visible("#pl.mini"), "compare"); x.click("#pmax"); x.click("#plike"); x.wait_for_timeout(500); need(rows() > 5, "more like this"); x.click("#pstop")
        x.click("#exp"); x.click("#ctitles"); x.wait_for_timeout(200); need(x.inner_text("#copied"), "export"); x.click("#xx")
        x.click("#none"); x.wait_for_timeout(200); x.click("#big"); x.wait_for_timeout(300)
        x.click(".box [data-s='2']"); x.wait_for_timeout(500); need(where() != total and "style=" in x.url, "a group in the picture"); x.click(".box [data-s='2']"); x.wait_for_timeout(300); x.click("#sml")
        for button, page_ in (("tocomp", "comps"), ("toforms", "forms"), ("toterms", "terms"), ("tonames", "names"), ("topieces", "pieces"), ("toalbums", "albums")):
            x.click(".dock [data-w=browse]"); x.click("#" + button); x.wait_for_timeout(900); need(x.is_visible("#" + page_), page_)
        x.locator("#albums [data-aw]").nth(3).click(); x.wait_for_timeout(300); w = where(); again(); x.wait_for_timeout(700); need(where() == w, f"album after a reload: {w} / {where()}")
        x.click(".dock [data-w=browse]"); x.click("#tosug"); need(x.is_visible("#sugl"), "suggest a recording")
        need(not x.errors, str(x.errors)); x.context.close()
        for lang in "nl fr de it es pt br ru zh tw ja ko".split():
            x = visit(f"new/{name}/?lang={lang}", 360, 740)
            need(rows() == 50 and x.evaluate("document.documentElement.scrollWidth") <= 360 and not x.errors, f"{lang}: {x.errors}")
            print(name, lang, x.inner_text("h1"), "|", x.inner_text("#where")); x.context.close()
        x = visit(f"new/{name}/?lang=en", 1280, 900)
        need(x.is_visible("#filt") and x.is_visible(".box") and x.is_visible("#often"), "computer"); x.click("#grps [data-s='1']"); x.click("#p50"); x.wait_for_timeout(300); need(x.is_visible("#pl") and not x.errors, "player on a computer"); x.context.close()
    # the addresses of before: on to the page in new/, with language and choices
    if not sys.argv[1:] or "all" in sys.argv:
        for old, to in (("", "all"), ("all/", "all"), ("squeezebox/", "squeezebox"), ("plucky/", "plucky"), ("windy/", "windy")):
            x = b.new_context(viewport={"width": 390, "height": 844}).new_page(); x.route(lambda u: not u.startswith(BASE), lambda r: r.abort())
            x.goto(BASE + old + "?lang=nl#ins=3"); x.wait_for_url("**/new/**", timeout=30000); x.wait_for_function(READY, timeout=120000); x.wait_for_timeout(1000)
            if not x.url.startswith(BASE + f"new/{to}/?lang=nl") or x.input_value("#ins") != "3" or x.evaluate("document.documentElement.lang") != "nl" or x.locator('meta[name="robots"]').count():
                bad.append(f"/{old} does not forward well: {x.url}")
            print("/" + old, "->", x.url.replace(BASE, "/")); x.context.close()
print("all fine" if not bad else "\n".join(bad))
sys.exit(bool(bad))
