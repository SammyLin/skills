#!/usr/bin/env python3
"""One-time bootstrap: write the live App Store listing into ASO_DIR/<locale>.json.

Run it once when adopting the flow so the repo starts from exactly what is on the store
(a read-only asc_submit.py --prepare afterwards should report every locale "unchanged").
From then on the JSON files are the source; edit them, never the App Store Connect web form.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asc  # noqa: E402

st, d = asc.call(f"/v1/apps/{asc.APP_ID}/appStoreVersions?filter[platform]=IOS&limit=10")
vers = d["data"]
src = next((v for v in vers if v["attributes"]["appStoreState"] == "READY_FOR_SALE"), vers[0] if vers else None)
if not src:
    sys.exit("!! the app has no version yet")
print("exporting", src["attributes"]["versionString"], src["attributes"]["appStoreState"])
st, il = asc.call(f"/v1/apps/{asc.APP_ID}/appInfos")
info = il["data"][0]
st, il = asc.call(f"/v1/appInfos/{info['id']}/appInfoLocalizations?limit=50")
infos = {x["attributes"]["locale"]: x["attributes"] for x in il["data"]}
st, vl = asc.call(f"/v1/appStoreVersions/{src['id']}/appStoreVersionLocalizations?limit=50")
out_dir = os.path.join(asc.ROOT, asc.ASO_DIR)
os.makedirs(out_dir, exist_ok=True)
for x in vl["data"]:
    a = x["attributes"]; loc = a["locale"]; f = infos.get(loc, {})
    out = {"name": f.get("name") or "", "subtitle": f.get("subtitle") or "",
           "promotionalText": a.get("promotionalText") or "", "whatsNew": a.get("whatsNew") or "",
           "keywords": a.get("keywords") or "", "description": a.get("description") or "",
           "supportUrl": a.get("supportUrl") or "", "marketingUrl": a.get("marketingUrl") or "",
           "privacyPolicyUrl": f.get("privacyPolicyUrl") or ""}
    out = {k: v for k, v in out.items() if v or k == "whatsNew"}
    with open(os.path.join(out_dir, f"{loc}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1); fh.write("\n")
    print("  wrote", loc)
