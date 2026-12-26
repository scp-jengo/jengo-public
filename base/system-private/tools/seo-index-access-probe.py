#!/usr/bin/env python3
"""
seo-index-access-probe.py <domain>

One-shot answer to "what can an agent do about this domain's search-index presence right now?"
Built for the SEO Visibility Agent tickets ("not in search index", "Search Console needed").
Prints facts only, never a secret. Read-only: no DNS writes, no property changes.

Checks:
  1. Site basics: homepage / robots.txt / wp-sitemap.xml status, meta+header noindex, sitemap URL count
  2. Cloudflare (vault, all zones on the main account): is the zone there,
     which account, can DNS records be listed (=> a DNS TXT verification record is agent-doable)
  3. Google (vault service account): token exchange, then Search Console + Site Verification
     API status. accessNotConfigured = the API is switched off in the GCP project (human enables it);
     property 403 = add the service account as a user; 401 = key rotated.

Needs: pyjwt + cryptography (google-auth is NOT installed on the dev server).
"""
import importlib.util
import json
import re
import sys
import time
import urllib.error
import urllib.request

VAULT = r"<jengo-root>\jengo-system-private\tools\vault-api.py"
_spec = importlib.util.spec_from_file_location("vault_api", VAULT)
_vault = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_vault)


def http(url, headers=None, data=None, method=None):
    h = {"User-Agent": "Mozilla/5.0 (compatible; jengo-seo-probe)"}
    h.update(headers or {})
    req = urllib.request.Request(url, headers=h, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")
    except Exception as e:  # network error
        return 0, {}, f"{type(e).__name__}: {e}"


def site_basics(domain):
    print(f"== site basics: {domain}")
    base = f"https://{domain}"
    st, hd, body = http(base + "/")
    robots_meta = re.findall(r"<meta[^>]+name=['\"]robots['\"][^>]*>", body, re.I)
    canon = re.findall(r"<link[^>]+rel=[\"']canonical[\"'][^>]*href=[\"']([^\"']+)", body, re.I)
    print(f"  homepage HTTP {st} | X-Robots-Tag: {hd.get('X-Robots-Tag') or hd.get('x-robots-tag') or '-'} | meta robots: {robots_meta or '-'} | canonical: {canon[:1] or '-'}")
    st, _, body = http(base + "/robots.txt")
    print(f"  robots.txt HTTP {st} | {' '.join(body.split())[:160]}")
    st, _, body = http(base + "/wp-sitemap.xml")
    locs = re.findall(r"<loc>([^<]+)</loc>", body)
    print(f"  wp-sitemap.xml HTTP {st} | child sitemaps: {len(locs)}")
    total = 0
    for loc in locs:
        s2, _, b2 = http(loc)
        total += len(re.findall(r"<loc>", b2)) if s2 == 200 else 0
    if locs:
        print(f"  total URLs across child sitemaps: {total}")
    st, _, _ = http(base + "/indexnow.txt")
    print(f"  /indexnow.txt HTTP {st} (a real IndexNow key file is served at /<key>.txt; this only shows the naive guess)")


def cloudflare(domain):
    print("== Cloudflare (vault)")
    c = _vault._fetch_credential(<project>, <id>)
    if not c:
        print("  credential not fetched")
        return
    auth = {"Authorization": "Bearer " + c["password"]}
    st, _, body = http(f"https://api.cloudflare.com/client/v4/zones?name={domain}", auth)
    j = json.loads(body) if body.startswith("{") else {}
    zones = j.get("result") or []
    if not zones:
        print(f"  HTTP {st} | no zone named {domain} visible to this token (zone on another account, or subdomain)")
        return
    z = zones[0]
    print(f"  zone {z['name']} id={z['id']} account={z['account']['id']} status={z['status']}")
    st, _, body = http(f"https://api.cloudflare.com/client/v4/zones/{z['id']}/dns_records?per_page=5", auth)
    j = json.loads(body) if body.startswith("{") else {}
    print(f"  DNS records list HTTP {st} success={j.get('success')} (True => DNS TXT/CNAME verification records are agent-doable)")


def google():
    print("== Google service account (vault)")
    try:
        import jwt  # pyjwt
    except ImportError:
        print("  pyjwt not installed (pip install pyjwt cryptography)")
        return
    c = _vault._fetch_credential(<project>, <id>)
    if not c:
        print("  credential not fetched")
        return
    sa = json.loads(c["password"])
    if isinstance(sa, str):
        sa = json.loads(sa)
    now = int(time.time())
    scope = "https://www.googleapis.com/auth/siteverification https://www.googleapis.com/auth/webmasters"
    assertion = jwt.encode({"iss": sa["client_email"], "scope": scope, "aud": sa["token_uri"], "iat": now, "exp": now + 3000},
                           sa["private_key"], algorithm="RS256")
    st, _, body = http(sa["token_uri"], {"Content-Type": "application/x-www-form-urlencoded"},
                       ("grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=" + assertion).encode(), "POST")
    print(f"  token exchange HTTP {st}")
    if st != 200:
        print("  " + body[:200].replace("\n", " "))
        return
    tok = {"Authorization": "Bearer " + json.loads(body)["access_token"]}
    for name, url in (("Search Console sites", "https://www.googleapis.com/webmasters/v3/sites"),
                      ("Site Verification", "https://www.googleapis.com/siteVerification/v1/webResource")):
        st, _, body = http(url, tok)
        reason = re.findall(r'"reason":\s*"([^"]+)"', body)
        detail = "OK " + " ".join(body.split())[:140] if st == 200 else f"reason={reason[:1] or '-'}"
        print(f"  {name}: HTTP {st} {detail}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    d = sys.argv[1].lower().replace("https://", "").strip("/")
    site_basics(d)
    cloudflare(d)
    google()
