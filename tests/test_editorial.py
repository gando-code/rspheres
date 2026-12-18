import unittest

from rspheres.editorial import arxiv_candidates, build, official_candidates


class EditorialTests(unittest.TestCase):
    def test_raw_feeds_and_official_links(self):
        feed = b'''<rss><channel>
        <item><title>Asteroid survey orbit</title><link>https://arxiv.org/abs/2612.12345</link></item>
        <item><title>Asteroid survey orbit</title><link>https://example.org/abs/2612.12345</link></item>
        </channel></rss>'''
        self.assertEqual(list(arxiv_candidates(feed)), [
            ('https://arxiv.org/abs/2612.12345', 'Asteroid survey orbit', ['01'])
        ])
        html = b'''<a href="/valid?ref=home#news"><span>Commissioning</span> update</a>
        <a href="https://unrelated.example/">Commissioning</a>'''
        self.assertEqual(list(official_candidates(html, 'https://archive.example/', ('06',), 'commissioning')), [
            ('https://archive.example/valid', 'Commissioning update', ('06',))
        ])

    def test_read_review_and_rate_limit_status(self):
        url = 'https://arxiv.org/abs/2612.12345'
        first = {'date_utc': '2026-12-17', 'literature': {'capabilities': {
            '01': {'status': 'source_unavailable'}, '02': {'status': 'skipped_after_rate_limit'}
        }}}
        second = {'date_utc': '2026-12-18'}

        def sources(_):
            yield 'available', {'status': 'checked'}, [(url, 'Candidate', ('01',))]
            yield 'rate_limited', {'status': 'unavailable'}, []

        result = build(first, {}, '', sources)
        self.assertEqual(result['crossref_gaps'], ['01', '02'])
        self.assertEqual(result['persistent_source_gaps'], [])
        self.assertEqual(result['candidates'][0]['url'], url)
        reviewed = build(second, result, f'[Source]({url})', sources)
        self.assertEqual(reviewed['persistent_source_gaps'], ['rate_limited'])
        self.assertEqual(reviewed['candidates'], [])
