#!/usr/bin/env python3
"""Rebuilds lang/tw.json (Traditional Chinese, Taiwan) from lang/zh.json. Needs: pip install opencc-python-reimplemented

Texts listed in tools/data/tw-overrides.json keep their own wording.
"""
import json
import opencc
from common import ROOT, load, save

convert = opencc.OpenCC("s2twp").convert
words = {k: convert(v) for k, v in load("lang/zh.json").items()}
words.update(json.loads((ROOT / "tools/data/tw-overrides.json").read_text(encoding="utf-8")))
save("lang/tw.json", words)
print(len(words), "texts written to lang/tw.json")
