"""App Store Connect API helper shared by the release scripts, plus the per-app settings.

Keys come from the environment: ASC_KEY_ID, ASC_ISSUER_ID, and ASC_KEY_PATH (defaults to
~/.appstoreconnect/AuthKey_<id>.p8). Never commit them.

ASC_READ_ONLY=1 turns every POST/PATCH/DELETE into a printout of what would have been sent.
That one switch is what makes a dry run of the whole submit flow safe, even against a version
that is in review.
"""
import base64, json, os, pathlib, re, subprocess, sys, time, urllib.error, urllib.request

# ---- per-app settings ---------------------------------------------------------------
APP_ID = "0000000000"          # App Store Connect → App Information → Apple ID
PROJECT_YML = "ios/project.yml"  # XcodeGen spec holding MARKETING_VERSION (path from repo root)
ASO_DIR = "docs/aso"            # store text: one <locale>.json per App Store locale
BUILD_BASE = 0                  # build number = BUILD_BASE + commit count; raise it if App
                                # Store Connect already has bigger numbers than the commit count
# -------------------------------------------------------------------------------------

BASE = "https://api.appstoreconnect.apple.com"
READ_ONLY = os.environ.get("ASC_READ_ONLY") == "1"
ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                      cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()


def marketing_version():
    text = open(os.path.join(ROOT, PROJECT_YML), encoding="utf-8").read()
    return re.search(r'MARKETING_VERSION:\s*"?([0-9.]+)"?', text).group(1)


def build_number(rev="HEAD"):
    """Same commit → same number, so the submit job can find the build TestFlight got."""
    if subprocess.run(["git", "rev-parse", "--is-shallow-repository"], capture_output=True, text=True,
                      cwd=ROOT).stdout.strip() == "true":
        sys.exit("!! shallow clone: the commit count is wrong. Check out with fetch-depth: 0")
    n = subprocess.run(["git", "rev-list", "--count", rev], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    return str(BUILD_BASE + int(n))


def store_text():
    d = os.path.join(ROOT, ASO_DIR)
    return {f[:-5]: json.load(open(os.path.join(d, f), encoding="utf-8"))
            for f in sorted(os.listdir(d)) if f.endswith(".json")}


def _key():
    kid = os.environ.get("ASC_KEY_ID") or sys.exit("!! ASC_KEY_ID is not set")
    iss = os.environ.get("ASC_ISSUER_ID") or sys.exit("!! ASC_ISSUER_ID is not set")
    path = os.path.expanduser(os.environ.get("ASC_KEY_PATH") or f"~/.appstoreconnect/AuthKey_{kid}.p8")
    return kid, iss, path


def _token():
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

    kid, iss, path = _key()
    key = serialization.load_pem_private_key(pathlib.Path(path).read_bytes(), password=None)
    b64 = lambda d: base64.urlsafe_b64encode(d).rstrip(b"=")
    head = b64(json.dumps({"alg": "ES256", "kid": kid, "typ": "JWT"}).encode())
    now = int(time.time())
    body = b64(json.dumps({"iss": iss, "iat": now - 60, "exp": now + 1200, "aud": "appstoreconnect-v1"}).encode())
    r, s = decode_dss_signature(key.sign(head + b"." + body, ec.ECDSA(hashes.SHA256())))
    return (head + b"." + body + b"." + b64(r.to_bytes(32, "big") + s.to_bytes(32, "big"))).decode()


_tok = [None, 0]


def call(path, method="GET", body=None):
    """Returns (HTTP status, JSON or error text). In read-only mode writes return (0, {})."""
    if method != "GET" and READ_ONLY:
        print(f"    [read-only, not sent] {method} {path} {json.dumps(body, ensure_ascii=False)[:200] if body else ''}")
        return 0, {}
    if time.time() - _tok[1] > 900:   # tokens last 20 min; waiting for a build can take longer
        _tok[:] = [_token(), time.time()]
    req = urllib.request.Request(path if path.startswith("http") else BASE + path,
                                 data=json.dumps(body).encode() if body else None, method=method,
                                 headers={"Authorization": "Bearer " + _tok[0], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return r.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:1500].decode("utf-8", "replace")
