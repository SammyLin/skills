#!/usr/bin/env python3
"""Score a store listing the way AppTweak's ASO Score does (reverse-engineered estimate).

    python3 aso_score.py listing.json            # human-readable report
    python3 aso_score.py listing.json --json     # machine-readable

listing.json (omit a key, or set it to null, when it could not be read; it is then not scored):

    {
      "platform": "ios",                 # "ios" or "android"
      "name": "...",                     # iOS name / Play title
      "subtitle": "...",                 # iOS only
      "promo_text": "...",               # iOS only; "" = empty
      "short_description": "...",        # Android only
      "description": "...",              # iOS description / Play full description
      "keywords": "a,b,c",               # iOS keyword field, optional (checked, not scored)
      "screenshots": 5,
      "preview_videos": 0,               # iOS preview videos / Play promo video (0 or 1)
      "feature_graphic": true,           # Android only
      "size_mb": 132.6,
      "rating": 4.93,                    # no ratings yet: "rating": null, "rating_count": 0
      "rating_count": 14,
      "last_update": "2026-11-16"        # YYYY-MM-DD
    }

Thresholds and weights are in RULES below; SKILL.md explains where they come from.
Standard library only.
"""
import argparse
import datetime
import json
import sys

GREEN, YELLOW, RED = 1.0, 0.5, 0.0
LIGHT = {GREEN: "green", YELLOW: "yellow", RED: "red"}


def text_light(text, green, red_max=None):
    """Light for a text field: green at >= green chars, red when empty or <= red_max, else yellow."""
    n = len(text)
    if n >= green:
        return GREEN, n
    if n == 0 or (red_max is not None and n <= red_max):
        return RED, n
    return YELLOW, n


def text_light_empty_yellow(text):
    n = len(text)
    return (GREEN if n >= 1 else YELLOW), n


def count_light(n, green):
    if n >= green:
        return GREEN
    return YELLOW if n >= 1 else RED


def details(listing, today):
    out = {}
    if listing.get("size_mb") is not None:
        size = listing["size_mb"]
        out["size"] = (GREEN if size <= 200 else YELLOW, f"{size} MB")
    if listing.get("rating") is not None or listing.get("rating_count") is not None:
        r, c = listing.get("rating") or 0, listing.get("rating_count") or 0
        light = GREEN if c and r >= 4.0 else YELLOW if c and r >= 3.0 else RED
        out["ratings"] = (light, f"{r} avg, {c} ratings")
    if listing.get("last_update"):
        days = (today - datetime.date.fromisoformat(listing["last_update"])).days
        light = GREEN if days <= 90 else YELLOW if days <= 180 else RED
        out["versions"] = (light, f"updated {days} days ago")
    return out


def score(listing, today=None):
    today = today or datetime.date.today()
    ios = listing.get("platform", "ios") == "ios"
    texts, visuals = {}, {}

    def has(k):
        return listing.get(k) is not None

    if has("name"):
        l, n = text_light(listing["name"], 24, red_max=15)
        texts["name"] = (l, f"{n}/30 chars")
    if ios:
        if has("subtitle"):
            l, n = text_light(listing["subtitle"], 26, red_max=12)
            texts["subtitle"] = (l, f"{n}/30 chars")
        if has("promo_text"):
            l, n = text_light_empty_yellow(listing["promo_text"])
            texts["promo_text"] = (l, f"{n}/170 chars")
    elif has("short_description"):
        l, n = text_light(listing["short_description"], 64)
        texts["short_description"] = (l, f"{n}/80 chars")
    if has("description"):
        l, n = text_light(listing["description"], 1000, red_max=500)
        texts["description"] = (l, f"{n}/4000 chars")

    if has("screenshots"):
        n = listing["screenshots"]
        visuals["screenshots"] = (count_light(n, 5), f"{n}/{10 if ios else 8}")
    if has("preview_videos"):
        n = listing["preview_videos"]
        visuals["preview_video" if ios else "promo_video"] = (GREEN if n >= 1 else RED, str(n))
    if not ios and has("feature_graphic"):
        visuals["feature_graphic"] = (GREEN if listing["feature_graphic"] else RED,
                                      "present" if listing["feature_graphic"] else "missing")

    det = details(listing, today)

    weights = ({"screenshots": 0.64, "preview_video": 0.36} if ios else
               {"screenshots": 0.5, "promo_video": 0.25, "feature_graphic": 0.25})

    # Weights fitted to AppTweak on three apps (see SKILL.md, Calibration): every sub-score matches,
    # the overall score within 1 point.
    text_w = ({"name": 0.2, "subtitle": 0.4, "promo_text": 0.2, "description": 0.2} if ios else
              {"name": 0.3, "short_description": 0.4, "description": 0.3})
    detail_w = {"size": 0.19, "ratings": 0.62, "versions": 0.19}

    def weighted(group, w):
        if not group:
            return None
        total = sum(w[k] for k in group)
        return round(100 * sum(v[0] * w[k] for k, v in group.items()) / total)

    subs = {"texts": weighted(texts, text_w), "visuals": weighted(visuals, weights),
            "details": weighted(det, detail_w)}
    group_w = {"texts": 0.34, "visuals": 0.27, "details": 0.39}
    known = {k: v for k, v in subs.items() if v is not None}
    overall = (round(sum(v * group_w[k] for k, v in known.items()) / sum(group_w[k] for k in known))
               if known else None)

    checks = []
    if ios and has("keywords") and listing["keywords"]:
        kw = listing["keywords"]
        if " " in kw:
            checks.append("keyword field contains spaces; use commas only")
        if len(kw) > 100:
            checks.append(f"keyword field is {len(kw)} chars; the limit is 100")
        shown = (listing.get("name") or "") + (listing.get("subtitle") or "")
        dup = [k for k in kw.split(",") if k and k in shown]
        if dup:
            checks.append("keywords already in name/subtitle: " + ", ".join(dup))
    for k, lim in (("name", 30), ("subtitle", 30), ("promo_text", 170),
                   ("short_description", 80), ("description", 4000)):
        if has(k) and len(listing[k]) > lim:
            checks.append(f"{k} is {len(listing[k])} chars; the limit is {lim}")

    return {
        "platform": "ios" if ios else "android",
        "overall": overall,
        "subscores": subs,
        "elements": {g: {k: {"light": LIGHT[v[0]], "state": v[1]} for k, v in grp.items()}
                     for g, grp in (("texts", texts), ("visuals", visuals), ("details", det))},
        "checks": checks,
        "provisional": not ios,
    }


def report(r):
    lines = [f"ASO score (estimate): {r['overall']}"
             + ("  [Google Play thresholds are provisional]" if r["provisional"] else "")]
    for g, grp in r["elements"].items():
        lines.append(f"\n{g.upper()}: {r['subscores'][g]}%")
        for k, v in grp.items():
            lines.append(f"  {v['light']:<6} {k:<18} {v['state']}")
    if r["checks"]:
        lines.append("\nCHECKS")
        lines += [f"  - {c}" for c in r["checks"]]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("listing")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--today", help="YYYY-MM-DD, for reproducible runs")
    a = ap.parse_args()
    with open(a.listing, encoding="utf-8") as f:
        listing = json.load(f)
    today = datetime.date.fromisoformat(a.today) if a.today else None
    r = score(listing, today)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else report(r))


if __name__ == "__main__":
    sys.exit(main())
