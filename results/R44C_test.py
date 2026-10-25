"""Synthetic-only test of both form factors; standard library, no LMS calls."""
import copy
import html.parser
import sys
import time
import tracemalloc
import unittest
import R44C_offline_postcard as p

class SemanticParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__();self.text='';self.anchors=0;self.sections=0
    def handle_starttag(self,tag,attrs):
        if tag == 'a': self.anchors+=1
        if tag == 'section':self.sections+=1
    def handle_data(self,data):self.text+=data+' '

class R44CTests(unittest.TestCase):
    def test_formal_only_blind_spot(self):
        d=p.sample()
        self.assertEqual(sum(x['source']=='formal' and x['id'].startswith('F') for x in d['items']),48)
        self.assertEqual(sum(x['source']=='stream' for x in d['items']),1)
        self.assertEqual(p.summarize(d)['missing'],14)
    def test_conflict_not_missing(self):
        s=p.summarize(p.sample());self.assertEqual(s['missing'],14)
        self.assertIn('conflict',[x['status'] for x in s['action']])
    def test_blocked_never_all_clear(self):
        s=p.summarize(p.sample());self.assertIn('materials',s['unknown'])
        self.assertIn('NOT ALL CLEAR',p.text_view(s))
    def test_stale(self):
        d=p.sample();d['as_of']='2026-10-29';s=p.summarize(d)
        self.assertIn('snapshot aged 4 days',s['unknown'])
    def test_html_text_share_semantics(self):
        s=p.summarize(p.sample());h=p.html_view(s);t=p.text_view(s)
        parsed=SemanticParser();parsed.feed(h)
        for label in ('48 formal cards','14 shown missing','NOT ALL CLEAR','Announcement-only short essay','group_unverified'):
            self.assertIn(label,parsed.text)
            self.assertIn(label,t)
        self.assertEqual(parsed.anchors,0)
        self.assertEqual(parsed.sections,3)
    def test_html_injection_escaped(self):
        d=p.sample();d['items'][-1]['title']='<script>alert(1)</script>'
        out=p.html_view(p.summarize(d))
        self.assertNotIn('<script>',out)
        self.assertIn('&lt;script&gt;',out)
    def test_no_credential_fields_or_parent_post(self):
        h=p.html_view(p.summarize(p.sample()))
        self.assertNotIn('fetch(',h);self.assertNotIn('classroom.google.com',h)
        self.assertNotIn('gmail.com',h)

if __name__=='__main__':
    tracemalloc.start(); t=time.perf_counter();
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(R44CTests)
    res=unittest.TextTestRunner(verbosity=2).run(suite)
    elapsed=(time.perf_counter()-t)*1000
    current,peak=tracemalloc.get_traced_memory()
    print(f'SYNTHETIC ONLY; tests={res.testsRun}; failures={len(res.failures)}; errors={len(res.errors)}; elapsed_ms={elapsed:.2f}; peak_traced_KiB={peak/1024:.1f}')
    sys.exit(0 if res.wasSuccessful() else 1)
