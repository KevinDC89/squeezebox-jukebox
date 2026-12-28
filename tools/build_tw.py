#!/usr/bin/env python3
"""Rebuilds lang/tw.json (Traditional Chinese, Taiwan) from lang/zh.json. Needs: pip install opencc-python-reimplemented

Texts listed in tools/data/tw-overrides.json keep their own wording (Squeezebox Jukebox only).
Names of instruments that differ in Taiwan are in tools/data/pages.json, under "taiwan".
"""
import json
import opencc
from common import PAGE, SETTINGS, TOP, load, save

convert = opencc.OpenCC("s2twp").convert


def tw(text):
    text = convert(text).replace("賬", "帳")
    for word, other in SETTINGS["taiwan"].items():
        text = text.replace(word, other)
    return text


words = {k: tw(v) for k, v in load("lang/zh.json").items()}
if not PAGE:
    words.update(json.loads((TOP / "tools/data/tw-overrides.json").read_text(encoding="utf-8")))
save("lang/tw.json", words)
print(len(words), "texts written to lang/tw.json")
