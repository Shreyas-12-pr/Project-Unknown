import json,random
from pathlib import Path
from demo_reference import reference
from signaltrial.commercial import billing
from test_commercial import F4
from signaltrial.optimizer import fit
d=json.loads(Path('sample.json').read_text())
s=d['signals']
masks=[]
for m in range(256):
 required=[k for i,k in enumerate(s) if m&(1<<i)]
 winners=fit(s,d['train'],d['holdout'],required)[2]
 msk=next(sum(1<<i for i,k in enumerate(s) if k in names) for title,names,_ in winners if title=='Refit for 1 source losses')
 masks.append(msk)
random.seed(7)
trials=[]
keys='baseline candidate fixed rate minimum setup fee'.split()
for i in range(512):
 t={k:F4[k] if i==0 else str(random.choice((0,1,9999999,random.randrange(100000)))) for k in keys}
 b=billing(dict(F4,**t))
 trials.append([t,dict(before=int(float(b['before'])),after=int(float(b['after'])),monthly=int(float(b['gross'])),floor=b['floor'],net=int(float(b['net'])),payback=float(b['payback']) if b['payback'] else None)])
print(json.dumps([list(reference()),masks,trials]))
