"""Tiny Wayback helpers: CDX listing + cached raw snapshot fetch with retry."""
import json, os, signal, time, urllib.request, urllib.parse
UA = {"User-Agent": "fare-history-research"}
CACHE = os.path.join(os.path.dirname(__file__), "..", "cache")

def _get(url, tries=6):
    for i in range(tries):
        try:
            signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(TimeoutError('hard timeout')))
            signal.alarm(120)
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                body = r.read()
            signal.alarm(0)
            if b"Temporarily Offline" in body[:2000]:
                raise IOError("IA offline page")
            return body
        except Exception as e:
            signal.alarm(0)
            wait = 10 * (i + 1)
            print(f"  retry {i+1} in {wait}s: {e}")
            time.sleep(wait)
    raise IOError(f"failed: {url}")

def cdx(url, collapse="timestamp:8"):
    q = urllib.parse.urlencode({"url": url, "output": "json", "fl": "timestamp,original,statuscode,digest",
                                "filter": "statuscode:200", "collapse": collapse})
    rows = json.loads(_get("https://web.archive.org/cdx/search/cdx?" + q) or b"[]")
    return [dict(zip(rows[0], r)) for r in rows[1:]] if rows else []

def snapshot(ts, original):
    key = f"{ts}_{urllib.parse.quote(original, safe='')[:150]}"
    path = os.path.join(CACHE, key)
    if os.path.exists(path):
        return open(path, "rb").read()
    body = _get(f"https://web.archive.org/web/{ts}id_/{original}")
    os.makedirs(CACHE, exist_ok=True)
    open(path, "wb").write(body)
    time.sleep(1.5)
    return body
