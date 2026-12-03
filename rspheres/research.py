"""Bounded bibliographic intake. Metadata hits are candidates for human review."""

from datetime import date, timedelta
from hashlib import sha256
import json
import os
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .models import MODELS

LIMIT_BYTES = 1_000_000


def fetch(url: str) -> bytes:
    mail = os.environ.get("CROSSREF_MAILTO")
    agent = "RSpheres research watch (https://github.com/gando-code/rspheres)"
    if mail:
        agent = f"{agent}; mailto:{mail}"
    request = Request(url, headers={"User-Agent": agent, "Accept": "application/json"})
    with urlopen(request, timeout=15) as response:
        payload = response.read(LIMIT_BYTES + 1)
    if len(payload) > LIMIT_BYTES:
        raise ValueError("Crossref payload exceeded the size limit")
    return payload


def lookup(as_of: date) -> dict:
    start = as_of - timedelta(days=30)
    results = {}
    halted = False
    for model in MODELS:
        if halted:
            results[model.identifier] = {"status": "skipped_after_rate_limit"}
            continue
        params = urlencode({
            "query.bibliographic": model.query,
            "filter": f"from-pub-date:{start.isoformat()},until-pub-date:{as_of.isoformat()}",
            "rows": 15,
            "select": "DOI,title,published,type",
        })
        url = "https://api.crossref.org/works?" + params
        try:
            raw = fetch(url)
            items = json.loads(raw)["message"]["items"]
            candidates = {}
            for item in items:
                titles = item.get("title") or []
                doi = item.get("DOI", "").strip().lower()
                if not titles or not doi.startswith("10.") or "/" not in doi:
                    continue
                title = " ".join(titles[0].split())[:500]
                if not all(any(term in title.lower() for term in group) for group in model.terms):
                    continue
                candidates[doi] = {
                    "doi": doi, "title": title, "type": item.get("type"),
                    "published_date_parts": item.get("published", {}).get("date-parts"),
                }
            results[model.identifier] = {
                "status": "review_candidates" if candidates else "no_matches_under_query",
                "response_sha256": sha256(raw).hexdigest(),
                "candidates": [candidates[key] for key in sorted(candidates)],
            }
        except HTTPError as exc:
            results[model.identifier] = {"status": "source_unavailable", "reason": f"HTTP {exc.code}"}
            halted = exc.code == 429
        except (URLError, TimeoutError, OSError, KeyError, ValueError, TypeError) as exc:
            results[model.identifier] = {"status": "source_unavailable", "reason": type(exc).__name__}
        finally:
            results[model.identifier].update({"query": model.query, "request": url})
            if not halted:
                sleep(0.30)
    return {
        "source": "Crossref REST API", "date_field": "publication date",
        "from": start.isoformat(), "through": as_of.isoformat(),
        "scope": "DOI metadata search and title screening; partial coverage. "
                 "No occurrence estimates, literature verdicts or source-text ingestion.",
        "capabilities": results,
    }
