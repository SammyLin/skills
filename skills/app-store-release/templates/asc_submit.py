#!/usr/bin/env python3
"""Prepare and submit an App Store version (run by appstore-submit.yml, not from a laptop).

  python3 asc_submit.py --prepare   create the version if missing (MARKETING_VERSION), copy the review
                                    contact from an earlier version, write the store text from ASO_DIR
  python3 asc_submit.py --submit    wait for build BUILD_NUMBER to finish processing, attach it, submit

Screenshots are not touched: a new version keeps the previous one's.
ASC_READ_ONLY=1: change nothing, print what would change (diffs against the live version when the
new one doesn't exist yet). Run release_check.py first; it exports BUILD_NUMBER.
"""
import os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asc  # noqa: E402

mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode not in ("--prepare", "--submit"):
    sys.exit(__doc__)
call, app = asc.call, asc.APP_ID
EDITABLE = ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED")
APP_INFO_FIELDS = ("name", "subtitle", "privacyPolicyUrl")
VERSION_FIELDS = ("description", "keywords", "promotionalText", "supportUrl", "marketingUrl")
VERSION = asc.marketing_version()
if asc.READ_ONLY:
    print("== read-only: nothing will be written to App Store Connect ==")


def must(st, d, what):
    if st == 0:   # read-only, not sent
        return {"data": {}}
    if st not in (200, 201, 204):
        sys.exit(f"!! [{st}] {what}: {str(d)[:500]}")
    print("ok  " + what)
    return d


vers = must(*call(f"/v1/apps/{app}/appStoreVersions?filter[platform]=IOS&limit=20"), "read versions")["data"]
for v in vers:
    print(f"    {v['attributes']['versionString']:8s} {v['attributes']['appStoreState']}")
ver = next((v for v in vers if v["attributes"]["appStoreState"] in EDITABLE), None)
if ver and ver["attributes"]["versionString"] != VERSION:
    sys.exit(f"!! the editable version is {ver['attributes']['versionString']} but the project says {VERSION}")
same = next((v for v in vers if v["attributes"]["versionString"] == VERSION), None)
if not ver and same:
    # In review / approved / live: never touch it. This guard is what makes a tag push safe.
    if not asc.READ_ONLY:
        sys.exit(f"!! {VERSION} is {same['attributes']['appStoreState']} and can't be changed; bump MARKETING_VERSION")
    print(f"--  {VERSION} is {same['attributes']['appStoreState']}; read-only run diffs against it")
    ver = same
live = next((v for v in vers if v["attributes"]["appStoreState"] == "READY_FOR_SALE" and v is not ver), None)


def sync(kind, parent, parent_id, existing, loc, want):
    cur = existing.get(loc)
    if cur:
        diff = {k: v for k, v in want.items() if (cur["attributes"].get(k) or "") != v}
        if not diff:
            print(f"ok  {kind} {loc} unchanged")
            return
        print(f"..  {kind} {loc} changes: {', '.join(diff)}")
        must(*call(f"/v1/{kind}/{cur['id']}", "PATCH", {"data": {"type": kind, "id": cur["id"], "attributes": diff}}),
             f"{kind} {loc}")
    else:
        print(f"..  {kind} {loc} new")
        must(*call(f"/v1/{kind}", "POST", {"data": {"type": kind, "attributes": {"locale": loc, **want},
             "relationships": {parent: {"data": {"type": parent + "s", "id": parent_id}}}}}), f"{kind} {loc}")


def prepare():
    global ver
    if not ver:
        ver = must(*call("/v1/appStoreVersions", "POST", {"data": {"type": "appStoreVersions",
            "attributes": {"platform": "IOS", "versionString": VERSION},
            "relationships": {"app": {"data": {"type": "apps", "id": app}}}}}), f"create version {VERSION}")["data"]
        if not ver:   # read-only: the version wasn't created
            if not live:
                print(f"--  (read-only) {VERSION} doesn't exist yet; nothing to diff against")
                return
            print(f"--  (read-only) {VERSION} doesn't exist yet; diffing against live {live['attributes']['versionString']}")
            ver = live
    # A new version starts without a review contact: copy the latest one that has it.
    st, d = call(f"/v1/appStoreVersions/{ver['id']}/appStoreReviewDetail")
    if st == 200 and d.get("data"):
        print("ok  review contact present")
    else:
        src = None
        for v in vers:
            s2, r2 = call(f"/v1/appStoreVersions/{v['id']}/appStoreReviewDetail")
            if v["id"] != ver["id"] and s2 == 200 and r2.get("data"):
                src = r2["data"]["attributes"]; break
        if not src:
            sys.exit("!! no earlier version has a review contact; fill one in App Store Connect once")
        keep = ("contactFirstName", "contactLastName", "contactPhone", "contactEmail", "demoAccountRequired", "notes")
        must(*call("/v1/appStoreReviewDetails", "POST", {"data": {"type": "appStoreReviewDetails",
            "attributes": {k: src[k] for k in keep if src.get(k) is not None},
            "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": ver["id"]}}}}}),
            "review contact (copied)")
    texts = asc.store_text()
    # Name, subtitle and privacy URL live on the app info; a new version opens an editable copy.
    infos = must(*call(f"/v1/apps/{app}/appInfos"), "read app info")["data"]
    locked = ("READY_FOR_DISTRIBUTION", "READY_FOR_SALE")
    info = next((i for i in infos if (i["attributes"].get("appStoreState") or i["attributes"].get("state")) not in locked), None)
    if not info:
        if not asc.READ_ONLY:
            sys.exit("!! no editable app info")
        info = infos[0]
    have = {x["attributes"]["locale"]: x for x in
            must(*call(f"/v1/appInfos/{info['id']}/appInfoLocalizations?limit=50"), "read app info locales")["data"]}
    for loc, t in texts.items():
        sync("appInfoLocalizations", "appInfo", info["id"], have, loc, {k: t[k] for k in APP_INFO_FIELDS if k in t})
    have = {x["attributes"]["locale"]: x for x in
            must(*call(f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations?limit=50"), "read version locales")["data"]}
    for loc, t in texts.items():
        want = {k: t[k] for k in VERSION_FIELDS if k in t}
        if live:   # Apple rejects What's New on an app's first version
            want["whatsNew"] = t.get("whatsNew", "")
        sync("appStoreVersionLocalizations", "appStoreVersion", ver["id"], have, loc, want)


def submit():
    global ver
    if not ver and asc.READ_ONLY and live:
        print(f"--  (read-only) {VERSION} doesn't exist yet; rehearsing on live {live['attributes']['versionString']}")
        ver = live
    if not ver:
        sys.exit("!! no editable version; run --prepare first")
    build_no = os.environ.get("BUILD_NUMBER") or sys.exit("!! BUILD_NUMBER is not set (release_check.py sets it)")
    build = None
    for _ in range(40):   # processing takes minutes, sometimes half an hour
        st, d = call(f"/v1/builds?filter[app]={app}&filter[version]={build_no}&filter[preReleaseVersion.version]={VERSION}&limit=1")
        bs = d.get("data", []) if st == 200 else []
        state = bs[0]["attributes"]["processingState"] if bs else "NOT_FOUND"
        if state == "VALID":
            build = bs[0]; break
        if state in ("FAILED", "INVALID"):
            sys.exit(f"!! build {build_no} {state}")
        print(f"..  build {VERSION} ({build_no}) {state}, waiting 60 s"); time.sleep(60)
    if not build:
        sys.exit(f"!! build {build_no} is still not processed")
    print(f"ok  build {VERSION} ({build_no}) processed")
    must(*call(f"/v1/appStoreVersions/{ver['id']}/relationships/build", "PATCH",
               {"data": {"type": "builds", "id": build["id"]}}), f"attach build {build_no}")
    # Reuse a submission a failed earlier run left open.
    st, d = call(f"/v1/reviewSubmissions?filter[app]={app}&filter[state]=READY_FOR_REVIEW&filter[platform]=IOS")
    open_subs = d.get("data", []) if st == 200 else []
    if open_subs:
        sub = open_subs[0]["id"]; print("ok  reusing open review submission")
    else:
        sub = must(*call("/v1/reviewSubmissions", "POST", {"data": {"type": "reviewSubmissions",
            "attributes": {"platform": "IOS"}, "relationships": {"app": {"data": {"type": "apps", "id": app}}}}}),
            "create review submission")["data"].get("id", "(read-only)")
    st, d = call("/v1/reviewSubmissionItems", "POST", {"data": {"type": "reviewSubmissionItems", "relationships": {
        "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sub}},
        "appStoreVersion": {"data": {"type": "appStoreVersions", "id": ver["id"]}}}}})
    if st not in (0, 200, 201) and "already" not in str(d).lower():
        sys.exit(f"!! [{st}] add version to submission: {str(d)[:500]}")
    must(*call(f"/v1/reviewSubmissions/{sub}", "PATCH",
               {"data": {"type": "reviewSubmissions", "id": sub, "attributes": {"submitted": True}}}), "SUBMITTED for review")
    if asc.READ_ONLY:
        print("== read-only run finished: nothing submitted ==")


prepare() if mode == "--prepare" else submit()
