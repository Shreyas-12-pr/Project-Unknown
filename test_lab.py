import tempfile,unittest,sqlite3
from contextlib import closing
from lab import read,study,save,unique,replay
from report import render
from evaluate import evaluate
from stress import experiment
from pathlib import Path
class Lab(unittest.TestCase):
    def setUp(self):
        self.d=read('sample.json')[0]
        self.c=read('challenge.json')[0]
    def test_baseline(self):
        r=study(self.d,self.c)
        self.assertEqual(r['coverage'],[218,110,20])
        self.assertEqual(r['policies'][2]['audits'][2]['failures'],3)
    def test_mandatory(self):
        self.assertTrue(all('db_wait' in p['selected'] for p in study(self.d,self.c,['db_wait'])['policies']))
    def test_unknown(self):
        with self.assertRaises(ValueError):study(self.d,self.c,['other'])
    def test_manual(self):
        with self.assertRaises(ValueError):study(self.d,self.c,['db_wait'],['queue_depth'])
    def test_no_challenge(self):
        self.assertEqual(study(self.d,[])['policies'][0]['status'],'Incomplete')
    def test_leak(self):
        a=study(self.d,self.c)
        self.c[0][2]=12345
        self.assertEqual([p['selected'] for p in a['policies']],[p['selected'] for p in study(self.d,self.c)['policies']])
    def test_bad_challenge(self):
        with self.assertRaises(ValueError):study(self.d,self.d['train'])
    def test_keys(self):
        with self.assertRaises(ValueError):unique([('a',1),('a',2)])
    def test_escape(self):
        self.c[0][0]='<script>'
        page=render(dict(study(self.d,self.c),time='test',inputs=['a']))
        self.assertNotIn('<script>',page)
        self.assertIn('&lt;script&gt;',page)
    def test_history(self):
        with tempfile.TemporaryDirectory() as t:
            folder=Path(t)
            for i in (1,2):
                self.assertEqual(save(folder,dict(study(self.d,self.c),inputs=['a'])),i)
            with closing(sqlite3.connect(folder/'memory.sqlite')) as db:
                self.assertEqual(db.execute('select count(*) from runs').fetchone()[0],2)
    def test_stress(self):
        r=experiment()
        self.assertEqual((r['cost'],r['refit']['failures'],r['no_trace_detail']['failures']),(73,0,16))
    def test_floor(self):
        b=read('business.json')[0]
        b['minimum_invoice']=200000
        self.assertIn('nonpositive client benefit',evaluate(b,{'cost':73})['blockers'])
    def test_no_access(self):
        b=read('business.json')[0]
        self.assertEqual(evaluate(b,{'cost':73})['decision'],'Hold expansion')
