#!/usr/bin/env python3
"""Lint the store text in ASO_DIR/<locale>.json against App Store limits. No keys needed.

name/subtitle <= 30, keywords <= 100 (comma-separated, no empty terms), promotionalText <= 170,
description and whatsNew <= 4000, URLs must be https, no emoji (App Review rejects them).
whatsNew may be empty here; release_check.py requires it from the second release on.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asc  # noqa: E402

LIMITS = {"name": 30, "subtitle": 30, "keywords": 100, "promotionalText": 170, "description": 4000, "whatsNew": 4000}
REQUIRED = ("name", "subtitle", "keywords", "description")
URLS = ("supportUrl", "marketingUrl", "privacyPolicyUrl")
EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")

bad = False
print(f"{'locale':8}" + "".join(f"{k[:6]:>8}" for k in LIMITS) + "  status")
for loc, d in asc.store_text().items():
    errs = [f"{k} {len(d.get(k, ''))} > {lim}" for k, lim in LIMITS.items() if len(d.get(k, "")) > lim]
    errs += [f"{k} is empty" for k in REQUIRED if not d.get(k, "").strip()]
    errs += [f"{k} is not https" for k in URLS if k in d and not str(d[k]).startswith("https://")]
    if any(not t.strip() for t in d.get("keywords", "").split(",")):
        errs.append("empty keyword term")
    if EMOJI.search(json.dumps(d, ensure_ascii=False)):
        errs.append("contains emoji")
    print(f"{loc:8}" + "".join(f"{len(d.get(k, '')):>8}" for k in LIMITS) + f"  {'OK' if not errs else 'FAIL'}")
    for e in errs:
        print("   ERROR:", e)
    bad |= bool(errs)
sys.exit(1 if bad else 0)
