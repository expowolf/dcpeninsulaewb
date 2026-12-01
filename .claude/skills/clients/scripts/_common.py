"""Shared helpers for the clients prospecting pipeline. Standard library only."""
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

PIPELINE = Path("prospects/pipeline.json")
SUPPRESSION = Path("prospects/suppression.txt")

UA = "PeninsulaWebServices-Prospecting/1.0 (+https://peninsulaweb.services)"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s[:60] or "business"


def load_pipeline():
    if PIPELINE.exists():
        return json.loads(PIPELINE.read_text())
    return {"generated_at": now(), "area": "Door County, WI", "businesses": []}


def save_pipeline(data):
    PIPELINE.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = now()
    PIPELINE.write_text(json.dumps(data, indent=2))


def load_suppression():
    """Lowercased set of suppressed domains, emails and business names."""
    if not SUPPRESSION.exists():
        return set()
    out = set()
    for line in SUPPRESSION.read_text().splitlines():
        line = line.split("#")[0].strip().lower()
        if line:
            out.add(line)
    return out


def is_suppressed(biz, suppressed):
    if not suppressed:
        return False
    candidates = {biz.get("name", "").lower(), biz.get("slug", "").lower()}
    site = biz.get("website") or ""
    if site:
        candidates.add(domain_of(site))
    for email in (biz.get("contacts") or {}).get("emails", []):
        addr = email.get("value", "").lower()
        candidates.add(addr)
        if "@" in addr:
            candidates.add(addr.split("@", 1)[1])
    return bool(candidates & suppressed)


def domain_of(url):
    if not url:
        return ""
    try:
        host = urllib.parse.urlparse(url).netloc.lower()
    except ValueError:
        return ""
    return host[4:] if host.startswith("www.") else host


def env(name, required=True):
    val = os.environ.get(name, "").strip()
    if required and not val:
        sys.exit(
            f"Missing {name}. Export it or add it to your environment, then re-run.\n"
            f"See .claude/skills/clients/references/setup.md"
        )
    return val


def http_json(url, data=None, headers=None, method=None, timeout=25):
    """JSON request. Returns (status, parsed_body_or_None)."""
    body = json.dumps(data).encode() if data is not None else None
    hdrs = {"User-Agent": UA, "Accept": "application/json"}
    if body:
        hdrs["Content-Type"] = "application/json"
    hdrs.update(headers or {})
    req = urllib.request.Request(url, data=body, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8", "replace") or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:400]
        try:
            return e.code, json.loads(detail)
        except Exception:
            return e.code, {"error": detail}
    except Exception as e:
        return 0, {"error": str(e)}


def fetch_page(url, timeout=20):
    """Fetch a web page. Returns dict with status, html, headers, elapsed, error."""
    out = {"status": 0, "html": "", "headers": {}, "elapsed": None,
           "error": None, "final_url": url, "tls_ok": None}
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
    })
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read(600_000)
            out["status"] = r.status
            out["final_url"] = r.geturl()
            out["headers"] = {k.lower(): v for k, v in r.headers.items()}
            out["html"] = raw.decode("utf-8", "replace")
            out["tls_ok"] = out["final_url"].startswith("https://")
    except urllib.error.HTTPError as e:
        out["status"] = e.code
        out["error"] = f"HTTP {e.code}"
    except ssl.SSLError as e:
        out["error"] = f"TLS error: {e}"
        out["tls_ok"] = False
    except Exception as e:
        out["error"] = str(e)
    out["elapsed"] = round(time.time() - start, 2)
    return out


def find(businesses, place_id):
    for b in businesses:
        if b.get("place_id") == place_id:
            return b
    return None
