#!/usr/bin/env python3
"""Pre-submit checks. Any failure exits 1 and the submit job stops before writing anything.

  1. tag vX.Y(.Z) equals MARKETING_VERSION, and the tagged commit is on main (skipped without a tag)
  2. this commit's TestFlight build exists (build number = BUILD_BASE + commit count, as testflight.yml)
  3. every locale has What's New, different from the live version's (skipped before the first release)
  4. check_store_text.py passes

  python3 release_check.py              # tag from GITHUB_REF_TYPE / GITHUB_REF_NAME
  python3 release_check.py --tag v1.4   # locally (needs ASC keys in the environment)
On success writes BUILD_NUMBER to GITHUB_ENV so asc_submit.py attaches that exact build.
"""
import argparse, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import asc  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tag")
opt = ap.parse_args()
fails = []
ok = lambda m: print("ok  " + m)


def bad(m):
    print("!!  " + m)
    fails.append(m)


VERSION = asc.marketing_version()
tag = opt.tag or (os.environ.get("GITHUB_REF_NAME") if os.environ.get("GITHUB_REF_TYPE") == "tag" else None)

# 1
if tag:
    (ok if tag.lstrip("v") == VERSION else bad)(f"1 tag {tag} vs MARKETING_VERSION {VERSION}")
    on_main = subprocess.run(["git", "merge-base", "--is-ancestor", "HEAD", "origin/main"], cwd=asc.ROOT).returncode == 0
    (ok if on_main else bad)("1 tagged commit is on main" if on_main else
                             "1 tagged commit is not on main: tag the merged commit you tried on TestFlight")
else:
    print("--  1 no tag (manual run), version check skipped")

# 2
BUILD = asc.build_number()
sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=asc.ROOT).stdout.strip()
st, d = asc.call(f"/v1/builds?filter[app]={asc.APP_ID}&filter[version]={BUILD}&filter[preReleaseVersion.version]={VERSION}&limit=1")
if st != 200:
    sys.exit(f"!! [{st}] can't read builds: {str(d)[:300]}")
if d.get("data"):
    ok(f"2 build {VERSION} ({BUILD}) for {sha} is uploaded ({d['data'][0]['attributes']['processingState']})")
else:
    bad(f"2 no TestFlight build {VERSION} ({BUILD}) for {sha}: tag a commit that got a TestFlight build")

# 3
ours = {loc: t.get("whatsNew", "") for loc, t in asc.store_text().items()}
st, d = asc.call(f"/v1/apps/{asc.APP_ID}/appStoreVersions?filter[platform]=IOS&filter[appStoreState]=READY_FOR_SALE&limit=1")
if st != 200:
    sys.exit(f"!! [{st}] can't read versions: {str(d)[:300]}")
if not d.get("data"):
    print("--  3 nothing live yet (Apple takes no What's New on a first version), skipped")
else:
    lv = d["data"][0]
    st, d = asc.call(f"/v1/appStoreVersions/{lv['id']}/appStoreVersionLocalizations?limit=50")
    live = {x["attributes"]["locale"]: (x["attributes"].get("whatsNew") or "") for x in d.get("data", [])}
    print(f"..  3 comparing with live {lv['attributes']['versionString']}")
    for loc, text in ours.items():
        if not text.strip():
            bad(f"3 {loc} has no whatsNew")
        elif text.strip() == live.get(loc, "").strip():
            bad(f"3 {loc} whatsNew is the live version's, not updated")
        else:
            ok(f"3 {loc} whatsNew updated ({len(text)} chars)")

# 4
r = subprocess.run([sys.executable, os.path.join(here, "check_store_text.py")], capture_output=True, text=True)
print("\n".join("    " + line for line in (r.stdout + r.stderr).splitlines()))
(ok if r.returncode == 0 else bad)("4 check_store_text.py" + ("" if r.returncode == 0 else " failed (see above)"))

if fails:
    print(f"\n{len(fails)} check(s) failed: not submitting.")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as s:
            s.write("## Pre-submit checks failed, nothing submitted\n\n" + "\n".join(f"- {x}" for x in fails) + "\n")
    sys.exit(1)
if os.environ.get("GITHUB_ENV"):
    with open(os.environ["GITHUB_ENV"], "a") as e:
        e.write(f"BUILD_NUMBER={BUILD}\n")
print(f"\nall passed: submitting {VERSION} ({BUILD})")
