"""Enumerate explicit alternative symptoms and test all minimal fixes."""
from itertools import product,combinations
from lab import read,study,replay
import json
from pathlib import Path

def cases():
    templates=[
        ('normal',[200],[0,1],[0],[0],[0],[0],['ok'],['ok']),
        ('gateway',[502,503],[0,1],[0],[0],[0],[0],['error'],['edge']),
        ('worker',[202,502,503],[0,1],[1],[0,1],[0],[0],['pending','error'],['queue']),
        ('database',[502,503,504],[0,1],[0],[0,1],[1],[0,1],['slow','error'],['db'])]
    rows=[]
    for label,*options in templates:
        for vals in product(*options):
            rows.append([str(len(rows)),label,*vals])
    return rows

def experiment():
    data,_=read('sample.json')
    challenge,_=read('challenge.json')
    sig=data['signals']
    previous=study(data,challenge)['policies'][2]['selected']
    generated=cases()
    # Structured synthetic generator only. No real incidents.
    feasible=[]
    for n in range(1,len(sig)+1):
        for keys in combinations(sig,n):
            cost=sum(sig[k][1] for k in keys)
            if not replay(sig,keys,[],generated)['failures']:
                feasible.append((cost,keys))
    if not feasible:raise RuntimeError('No feasible policy')
    cost,keys=min(feasible)
    historical=data['train']+data['holdout']+challenge
    noisy=[r[:-1]+['generic'] for r in generated]
    return dict(no_trace_detail=replay(sig,list(sig),[],noisy),scenarios=len(generated),policies_passing=len(feasible),selected=keys,cost=cost,
        original_repair=replay(sig,previous,[],generated),refit=replay(sig,keys,[],generated),
        historical=replay(sig,keys,[],historical),
        warning='All examples are synthetic. Optimization and evaluation share the scenario grid. Trace labels are idealized. No deployment or savings claim.')
if __name__=='__main__': print(json.dumps(experiment(),indent=2))
