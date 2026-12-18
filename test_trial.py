import unittest,json,random,itertools
from pathlib import Path
from trial import run

class Test(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(Path("sample.json").read_text())
    def test_block(self):
        r=run(self.data)
        self.assertEqual((r['model_cost'],r['holdout']['failures']),(20,2))
        self.assertEqual(r['retrospective_repair']['replay']['failures'],0)
    def test_pass(self):
        del self.data['holdout'][1]
        self.assertEqual(run(self.data)['status'],'REVIEW only')
    def test_empty(self):
        self.data['holdout']=[]
        self.assertEqual(run(self.data)['status'],'NO holdout evidence')
    def test_duplicate(self):
        self.data['holdout'][0][0]='01'
        self.assertRaises(ValueError,run,self.data)
    def test_common_source(self):
        for v in self.data['signals'].values():v[0]='one'
        self.assertIn('INFEASIBLE',run(self.data)['status'])
    def test_random_oracle(self):
        rng=random.Random(42)
        for _ in range(100):
            sig={str(i):[str(rng.randrange(4)),rng.randint(1,10)] for i in range(6)}
            rows=[[str(j),str(j%2)]+[rng.randrange(3) for i in sig] for j in range(5)]
            out=run(dict(signals=sig,train=rows,holdout=[]))
            def ok(keys):
                for lost in {x[0] for x in sig.values()}:
                    seen={}
                    for row in rows:
                        key=tuple(row[int(k)+2] for k in keys if sig[k][0]!=lost)
                        if seen.setdefault(key,row[1])!=row[1]:return False
                return True
            costs=[sum(sig[k][1] for k in ks) for n in range(7) for ks in itertools.combinations(sig,n) if ok(ks)]
            self.assertEqual(out.get('model_cost'),min(costs,default=None))
