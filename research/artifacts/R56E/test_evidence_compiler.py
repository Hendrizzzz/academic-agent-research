import copy, unittest
from evidence_compiler import FACTS, COVERAGE, compile_case, fingerprint, render_html

class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.result = compile_case(FACTS, COVERAGE)
        self.items = {x['task']: x for x in self.result['items']}

    def test_stream_without_card_emerges(self):
        self.assertIn('Actionable Stream', ' '.join(self.items['One-page essay']['reasons']))

    def test_pdf_milestone_and_approval_block(self):
        self.assertIn('approval', ' '.join(self.items['Final build']['reasons']))

    def test_todo_vs_detail_conflict_not_hidden(self):
        item = self.items['Lab report']
        self.assertEqual(item['status'], 'graded')
        self.assertIn('Conflicting', ' '.join(item['reasons']))

    def test_denied_materials_cannot_be_all_clear(self):
        self.assertEqual(self.result['coverage_debt']['materials'], 'denied')
        self.assertFalse(self.result['all_clear'])

    def test_all_clear_requires_even_unscanned_channels(self):
        r = compile_case([dict(task='A',channel='coursework',view='detail',kind='status',value='turned_in',ref='mock://x')], {'coursework':'complete'})
        self.assertFalse(r['all_clear'])
        self.assertEqual(r['coverage_debt']['announcements'], 'not_scanned')

    def test_team_upload_receipt_cannot_be_inferred(self):
        self.assertIn('team', ' '.join(self.items['Team presentation']['reasons']).lower())

    def test_no_ai_personal_evidence(self):
        self.assertIn('Human-only', ' '.join(self.items['Reflective journal']['reasons']))

    def test_unknown_deadline_stays_unknown(self):
        self.assertIn('No verified due date', ' '.join(self.items['External form']['reasons']))

    def test_same_payload_different_polling_time_has_same_fingerprint(self):
        a=copy.deepcopy(FACTS); b=copy.deepcopy(FACTS)
        a[0]['fetched_at']=1; b[0]['fetched_at']=9999
        self.assertEqual(fingerprint(a),fingerprint(b))

    def test_html_sanitizes_injected_text(self):
        data=compile_case([dict(task='<script>alert(1)</script>',channel='announcements',view='stream',kind='action',value='todo',ref='mock://z')], COVERAGE)
        self.assertNotIn('<script>',render_html(data))

if __name__ == '__main__': unittest.main(verbosity=2)
