"""Collect public leads for editorial review without inferring scientific changes."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from .models import MODELS

ARXIV = ('astro-ph.EP', 'astro-ph.HE', 'astro-ph.SR', 'astro-ph.IM', 'astro-ph.CO', 'gr-qc')
OFFICIAL = {
    'Rubin releases': ('https://rubinobs.org/for-scientists/data-products/recent-data-releases', ('01', '02'), r'data.release|prompt products|data preview|early science'),
    'ESA NEOCC': ('https://neo.ssa.esa.int/', ('01', '02'), r'newsletter|ephemeris|observations|orbit|hera'),
    'Roman news': ('https://roman-docs.stsci.edu/roman-news-hub', ('06', '08'), r'commissioning|microlensing|cycle 2 call|archive open'),
    'NASA ROSES': ('https://science.nasa.gov/roses/', (), r'planetary|astrophysic|amendment|roses-'),
    'MPC releases': ('https://data.minorplanetcenter.net/', ('01', '02'), r'observation|orbit|release'),
}
STOPS = ('source_unavailable', 'skipped_after_rate_limit')
ID_PATTERN = re.compile(r'^/abs/((?:\d{4}\.\d{4,5}|[a-z.-]+/\d{7})(?:v\d+)?)$')


def fetch(url):
    request = Request(url, headers={'User-Agent': 'RSpheres evidence watch (https://github.com/gando-code/rspheres)'})
    with urlopen(request, timeout=15) as response:
        data = response.read(4_000_001)
    if len(data) > 4_000_000:
        raise ValueError('response exceeded 4 MB')
    return data


def arxiv_candidates(raw):
    for item in ElementTree.fromstring(raw).findall('./channel/item'):
        link = urlsplit(item.findtext('link', ''))
        identifier = ID_PATTERN.fullmatch(link.path)
        if link.hostname != 'arxiv.org' or not identifier:
            continue
        title = ' '.join(item.findtext('title', '').split())
        description = item.findtext('description', '')
        haystack = (title + ' ' + description).lower()
        ids = [model.identifier for model in MODELS
               if all(any(term in haystack for term in group) for group in model.terms)]
        if title and ids:
            yield ('https://arxiv.org/abs/' + identifier[1], title, ids)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.href = None
        self.fragments = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.href = dict(attrs).get('href')
            self.fragments = []

    def handle_data(self, data):
        if self.href:
            self.fragments.append(data)

    def handle_endtag(self, tag):
        if tag == 'a' and self.href:
            self.links.append((self.href, ' '.join(' '.join(self.fragments).split())))
            self.href = None


def official_candidates(raw, url, ids, pattern):
    page = Links()
    page.feed(raw.decode('utf-8', errors='replace'))
    if not page.links:
        raise ValueError('no links found')
    for href, title in page.links:
        link = urlsplit(urljoin(url, href))
        if (link.scheme == 'https' and link.netloc == urlsplit(url).netloc
                and link.path != urlsplit(url).path and re.search(pattern, title, re.I)):
            yield (link._replace(query='', fragment='').geturl(), title, ids)


def collect(spec):
    name, url, parser = spec
    try:
        raw = fetch(url)
        candidates = list(parser(raw))
    except (HTTPError, URLError, OSError, ValueError, ElementTree.ParseError) as exc:
        reason = f'HTTP {exc.code}' if isinstance(exc, HTTPError) else type(exc).__name__
        return name, {'url': url, 'status': 'unavailable', 'reason': reason}, []
    return name, {'url': url, 'status': 'checked', 'sha256': sha256(raw).hexdigest()}, candidates


def build(report, previous, editorial, sources):
    today = date.fromisoformat(report['date_utc'])
    expiry = (today - timedelta(days=14)).isoformat()
    last = previous.get('sources', {})
    coverage = {}
    queue = {c['url']: c for c in previous.get('candidates', []) if c['last_seen'] >= expiry}
    first_publication = today.isoformat()
    specs = [(f'arXiv {cat}', f'https://rss.arxiv.org/rss/{cat}', arxiv_candidates) for cat in ARXIV]
    specs.extend((name, url, lambda raw, url=url, ids=ids, pattern=pattern:
                  official_candidates(raw, url, ids, pattern))
                 for name, (url, ids, pattern) in OFFICIAL.items())
    for name, state, rows in sources(specs):
        coverage[name] = state
        if state['status'] == 'unavailable':
            state['unavailable_since'] = last.get(name, {}).get('unavailable_since', first_publication)
        for url, title, ids in rows:
            old = queue.get(url, {})
            queue[url] = {
                'url': url, 'title': title[:500],
                'capabilities': sorted(set(old.get('capabilities', [])) | set(ids)),
                'sources': sorted(set(old.get('sources', [])) | {name}),
                'first_seen': old.get('first_seen', first_publication), 'last_seen': first_publication,
            }
    metadata = report.get('literature', {}).get('capabilities', {})
    for key, result in metadata.items():
        for item in result.get('candidates', []):
            doi = item['doi']
            url = 'https://doi.org/' + doi
            old = queue.get(url, {})
            queue[url] = {
                'url': url, 'title': item['title'],
                'capabilities': sorted(set(old.get('capabilities', [])) | {key}),
                'sources': ['Crossref'], 'first_seen': old.get('first_seen', first_publication),
                'last_seen': first_publication,
            }
    used = set(re.findall(r'https?://[^\s)>]+', editorial))
    candidates = [c for url, c in queue.items() if url not in used]
    candidates.sort(key=lambda c: (c['first_seen'], c['url']), reverse=True)
    persistent = [name for name, state in coverage.items()
                  if state.get('unavailable_since', first_publication) < first_publication]
    return {
        'date_utc': first_publication, 'classification': 'unreviewed_research_leads',
        'sources': coverage, 'crossref_gaps': sorted(k for k, r in metadata.items() if r['status'] in STOPS),
        'persistent_source_gaps': sorted(persistent), 'candidates': candidates,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, default=Path('reports/latest.json'))
    parser.add_argument('--output', type=Path, default=Path('reports/editorial-queue.json'))
    parser.add_argument('--notes', type=Path, default=Path('docs/research-updates'))
    args = parser.parse_args()
    report = json.loads(args.report.read_text())
    previous = json.loads(args.output.read_text()) if args.output.exists() else {}
    notes = sorted(args.notes.glob('????-??-??-*.md'))
    editorial = '\n'.join(note.read_text() for note in notes[-14:])
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = build(report, previous, editorial, lambda specs: pool.map(collect, specs))
    result['last_editorial_note'] = notes[-1].as_posix() if notes else None
    result['report_sha256'] = sha256(args.report.read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
