#!/usr/bin/env python3
"""Offline tests: run `python3 -m unittest -v R24C_test.py` from this directory."""
import json
import subprocess
import sys
import threading
import unittest
from urllib.request import urlopen
from R24C_local_probe import Handler, evaluate, fixture, render
from http.server import ThreadingHTTPServer


class CoverageTests(unittest.TestCase):
    def test_baseline_counts_are_observations(self):
        e = evaluate(fixture())
        self.assertEqual((e['formal_cards_observed'],e['displayed_missing']), (48,14))
        self.assertTrue(e['verdict'].startswith('INCOMPLETE'))

    def test_hidden_stream_not_folded_into_formal_count(self):
        d=fixture()
        self.assertEqual(len(d['formal']),48)
        self.assertEqual(len([x for x in d['evidence'] if x['channel']=='Stream']),1)

    def test_silent_absence_not_all_clear(self):
        d=fixture()
        d['evidence']=[]
        d['channels']=[{'name':'Classwork','state':'checked'},{'name':'Stream','state':'unknown'}]
        self.assertIn('INCOMPLETE',evaluate(d)['verdict'])

    def test_conflict_and_team_not_verified_receipts(self):
        e=evaluate(fixture())
        self.assertTrue({'status','team'}.issubset(e['unresolved']))

    def test_no_work_does_not_certify_exhaustive(self):
        d=fixture()
        d['formal']=[]
        d['evidence']=[]
        d['channels']=[{'name':'Classwork','state':'checked'}]
        self.assertNotIn('all clear',evaluate(d)['verdict'].lower())

    def test_cli_and_local_http_share_identical_evaluation(self):
        cli=subprocess.check_output([sys.executable,'R24C_local_probe.py','--json'],text=True)
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        t=threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            base=f'http://127.0.0.1:{server.server_port}'
            via_http=json.load(urlopen(base+'/snapshot.json'))
            self.assertEqual(json.loads(cli)['evaluation'],via_http['evaluation'])
            page=urlopen(base+'/').read().decode()
            self.assertIn('Stream-only writing task',page)
            self.assertIn('role="status"',page)
            self.assertIn('Linked PDFs',page)
            self.assertNotIn('classroom.google.com/',page)
            with self.assertRaises(Exception): urlopen(base+'/write')
        finally:
            server.shutdown()
            server.server_close()


if __name__=='__main__': unittest.main()
