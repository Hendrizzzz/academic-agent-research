"""R59A deterministic OFFLINE public-source discovery and evidence-receipt test.
Run: python research/artifacts/R59A_crawl_fixture.py
All hostnames use reserved .test; no network, school data, or model calls.
This is not a production robots parser or a real-world recall benchmark.
"""
from dataclasses import dataclass
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urljoin
from xml.etree import ElementTree as ET
import unittest

BASE = "https://academic-fixture.test/"
PAGES = {
    BASE: '<html><a href="/linked">A</a><script>location.href="/js-only"</script></html>',
    BASE + 'linked': '<main><p>Linked page evidence.</p></main>',
    BASE + 'rss-only': '<main><p>RSS page evidence.</p></main>',
    BASE + 'map-only': '<main><p>Sitemap page evidence version ONE.</p></main>',
    BASE + 'manual-only': '<main><p>Student-curated article.</p></main>',
    BASE + 'js-only': '<main><p>Browser-rendered content.</p></main>',
}
SITEMAP = """<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>https://academic-fixture.test/map-only</loc><lastmod>2026-10-01</lastmod></url>
</urlset>"""
RSS = """<rss version="2.0"><channel><item><link>https://academic-fixture.test/rss-only</link>
</item></channel></rss>"""
EXPECTED = {BASE + x for x in ('linked', 'rss-only', 'map-only', 'manual-only', 'js-only')}

class VisibleLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.links.extend(v for k, v in attrs if k == 'href')

def discover():
    parser = VisibleLinks()
    parser.feed(PAGES[BASE])
    links = {urljoin(BASE, path) for path in parser.links}
    sitemap = {n.text for n in ET.fromstring(SITEMAP).iter() if n.tag.endswith('}loc')}
    rss = {n.text for n in ET.fromstring(RSS).iter('link') if n.text}
    saved = {BASE + 'manual-only'}
    return {'links': links, 'sitemap': sitemap, 'rss': rss, 'saved': saved}

def robots_gate(http_status, allowed=None):
    """Fail closed on uncertainty; full implementation needs RFC 9309."""
    if http_status in (500, 502, 503, 504) or http_status is None:
        return 'unreachable_do_not_fetch'
    if http_status == 200:
        return 'allowed' if allowed is True else 'denied_or_undetermined'
    if http_status in (404, 410):
        return 'no_robots_rules_but_check_site_terms'
    return 'undetermined_do_not_fetch'

@dataclass(frozen=True)
class EvidenceReceipt:
    url: str
    discovered_by: tuple
    source_sha256: str
    quote: str
    quote_start: int
    source_lastmod: str

def receipt(url, raw_html, quote, methods, claimed_lastmod):
    offset = raw_html.index(quote)
    return EvidenceReceipt(url, tuple(methods), sha256(raw_html.encode()).hexdigest(),
                           quote, offset, claimed_lastmod)

class Probe(unittest.TestCase):
    def test_discovery_union_and_negative_space(self):
        channels = discover()
        assert {k: len(v) for k, v in channels.items()} == {
            'links': 1, 'sitemap': 1, 'rss': 1, 'saved': 1}
        union = set.union(*channels.values())
        assert len(union) == 4
        assert EXPECTED - union == {BASE + 'js-only'}

    def test_sitemap_alone_is_not_complete(self):
        assert len(discover()['sitemap'] & EXPECTED) == 1

    def test_js_is_not_executed_in_html_link_parser(self):
        assert BASE + 'js-only' not in discover()['links']

    def test_robots_gate_distinguishes_failure_from_empty(self):
        assert robots_gate(503) == 'unreachable_do_not_fetch'
        assert robots_gate(200, False) == 'denied_or_undetermined'
        assert robots_gate(200, True) == 'allowed'

    def test_stale_lastmod_does_not_hide_content_change(self):
        url = BASE + 'map-only'
        old = receipt(url, PAGES[url], 'version ONE', ['sitemap'], '2026-10-01')
        new = receipt(url, PAGES[url].replace('version ONE', 'version TWO'),
                      'version TWO', ['sitemap'], '2026-10-01')
        assert old.source_lastmod == new.source_lastmod
        assert old.source_sha256 != new.source_sha256
        assert old.quote_start == new.quote_start

    def test_receipt_anchors_quote_and_discovery_path(self):
        url = BASE + 'rss-only'
        a = receipt(url, PAGES[url], 'RSS page evidence.', ['rss'], 'unknown')
        assert PAGES[url][a.quote_start:a.quote_start + len(a.quote)] == a.quote
        assert a.discovered_by == ('rss',)

if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Probe)
    run = unittest.TextTestRunner(verbosity=2).run(suite)
    channels = discover()
    union = set.union(*channels.values())
    print(f'OFFLINE FIXTURE: sitemap={len(channels["sitemap"])}/5; '
          f'links={len(channels["links"])}/5; '
          f'combined incl RSS + user saved={len(union)}/5; '
          f'unseen={sorted(EXPECTED - union)}')
    raise SystemExit(0 if run.wasSuccessful() else 1)
