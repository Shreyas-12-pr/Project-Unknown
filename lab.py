"""Local constrained hypothesis search, independent replay and evidence ledger."""
import argparse, sqlite3, json, hashlib, sys
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone
from itertools import combinations
from trial import run
from report import render

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def unique(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs):
        raise ValueError("Duplicate JSON keys")
    return d

def read(path):
    raw=Path(path).read_bytes()
    if len(raw)>2_000_000: raise ValueError("Input above 2 MB")
    return json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique),digest(raw)

def replay(signals,selection,old,new):
    """Alternative verifier constructs signatures after each outage."""
    fields=list(signals)
    if len(selection)!=len(set(selection)) or set(selection)-set(fields):
        raise ValueError("Unknown or duplicate signal in policy")
    rows=old+new
    pairs=[(i,j) for i,j in combinations(range(len(rows)),2)
           if j>=len(old) and rows[i][1]!=rows[j][1]]
    bad={}
    for lost in [None]+sorted({signals[k][0] for k in selection}):
        ix=[fields.index(k)+2 for k in selection if signals[k][0]!=lost]
        fingerprints=[tuple(row[x] for x in ix) for row in rows]
        for i,j in pairs:
            if fingerprints[i]==fingerprints[j]:
                bad.setdefault((i,j),dict(pair=[rows[i][0],rows[j][0]],
                                           outage=lost))
    return dict(checked=len(pairs),failures=len(bad),examples=list(bad.values())[:5])

def check(data,challenge):
    if not isinstance(data,dict) or set(data)!={'signals','train','holdout'}:
        raise ValueError("Expected signals, train and holdout")
    if not isinstance(challenge,list): raise ValueError("Challenge must be a list")
    sig=data['signals']
    if not isinstance(sig,dict) or len(sig)>12:
        raise ValueError("Lab limit is 12 signals")
    train,hold=data['train'],data['holdout']
    if not isinstance(train,list) or not isinstance(hold,list) or len(train)+len(hold)+len(challenge)>100:
        raise ValueError("Lab limit is 100 rows in total")
    r=run(data)
    # Challenge values are not passed into the optimizer when selecting policies.
    pool=train+hold
    if challenge:
        seen={row[0] for row in pool}
        for row in challenge:
            if (not isinstance(row,list) or len(row)!=2+len(sig) or
                not all(type(v)==str and v for v in row[:2]) or row[0] in seen or
                any(type(x) not in (str,int) for x in row[2:])):
                raise ValueError("Invalid challenge row or reused ID")
            seen.add(row[0])
    return r

def study(data,challenge,required=(),manual=None):
    first=check(data,challenge)
    sig=data['signals']
    if set(required)-set(sig): raise ValueError("Unknown mandatory field")
    train,hold=data['train'],data['holdout']
    policies=[]
    def evaluate(title,selection,fit):
        cost=sum(sig[k][1] for k in selection)
        audits=[replay(sig,selection,[],train),replay(sig,selection,train,hold),
                replay(sig,selection,train+hold,challenge)]
        if any(a['failures'] for a in audits): status="Blocked"
        elif not all(a['checked'] for a in audits): status="Incomplete"
        else: status="Review only"
        policies.append(dict(title=title,selected=selection,cost=cost,fit=fit,
                              audits=audits,status=status))
    evaluate('Full collection',list(sig),'None')
    if manual is not None:
        if set(required)-set(manual) or set(manual)-set(sig):raise ValueError('Invalid manual selection or missing mandatory field')
        evaluate('Manual comparison',manual,'User supplied')
    def include(keys): return [k for k in sig if k in set(keys)|set(required)]
    if 'selected' in first:
        evaluate('Initial selection',include(first['selected']),'Training')
        if not required:
            for a,b in zip(policies[-1]['audits'],[first['train'],first['holdout']]):
                if (a['checked'],a['failures'])!=(b['checked'],b['failures']):
                    raise RuntimeError("Independent verifier disagreed")
        if 'retrospective_repair' in first:
            evaluate('Additive repair',include(first['selected']+first['retrospective_repair']['add']),'Training + holdout')
    # Generate hypotheses for every permissible subset. Optimize at 0, 1 and 2
    # source losses. No challenge values are used here.
    known=train+hold
    diffs={tuple(k for k,x,y in zip(sig,a[2:],b[2:]) if x!=y)
           for a,b in combinations(known,2) if a[1]!=b[1]}
    diffs=sorted(diffs,key=len)
    winners={}; counts=[0,0,0]; tried=0
    names=list(sig)
    for n in range(1,len(names)+1):
        for sub in combinations(names,n):
            chose=set(sub)
            if set(required)-chose: continue
            tried+=1
            margin=3
            for diff in diffs:
                margin=min(margin,len({sig[k][0] for k in diff if k in chose}))
                if not margin: break
            for loss in range(margin):
                counts[loss]+=1
                candidate=(sum(sig[k][1] for k in sub),n,sub)
                if loss not in winners or candidate<winners[loss]: winners[loss]=candidate
    for loss,(_,_,sub) in sorted(winners.items()):
        evaluate(f'Refit for {loss} source losses',list(sub),'Training + holdout')
    for p in policies:
        failed=next((a for a in p['audits'] if a['failures']),None)
        if failed:
            e=failed['examples'][0]
            p['question']='Which independent readings separate records '+ ' and '.join(e['pair'])+'?'
        else:
            p['question']='Does this selection still work on a later independent incident window?'
    return dict(tried=tried,coverage=counts,required=list(required),policies=policies,
                rows=[len(train),len(hold),len(challenge)],source_count=len({v[0] for v in sig.values()}))

def save(out,result):
    out.mkdir(parents=True,exist_ok=True)
    result['time']=datetime.now(timezone.utc).isoformat()
    payload=json.dumps(result,ensure_ascii=False,indent=2)
    page=render(result)
    with closing(sqlite3.connect(out/'memory.sqlite')) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, utc TEXT, input_hash TEXT, report TEXT)')
        key=db.execute('INSERT INTO runs(utc,input_hash,report) VALUES (?,?,?)',
                       (result['time'],result['inputs'][0],payload)).lastrowid
    path=out/f'run-{key:04}'
    path.with_suffix('.json').write_text(payload,encoding='utf8')
    path.with_suffix('.html').write_text(page,encoding='utf8')
    print(path.with_suffix('.html'))
    return key

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dataset',nargs='?',default='sample.json')
    p.add_argument('--challenge')
    p.add_argument('--out',type=Path,default=Path('runs'))
    p.add_argument('--keep',action='append',default=[])
    p.add_argument('--manual',nargs='+')
    p.add_argument('--history',action='store_true')
    a=p.parse_args()
    if a.history:
        if not (a.out/'memory.sqlite').exists(): print('No runs');return
        with closing(sqlite3.connect(a.out/'memory.sqlite')) as db:
            for i,ts,h,j in db.execute('SELECT * FROM runs ORDER BY id DESC'):
                print(i,ts,h[:12],[(x['title'],x['status']) for x in json.loads(j)['policies']])
        return
    data,h=read(a.dataset)
    other,h2=read(a.challenge) if a.challenge else ([],None)
    result=study(data,other,a.keep,a.manual)
    result['inputs']=[h,h2]
    result['code']={k:digest(Path(__file__).with_name(k).read_bytes()) for k in ['lab.py','trial.py','report.py']}
    save(a.out,result)
    for x in result['policies']:
        print(x['title'],x['cost'],x['status'],[a['failures'] for a in x['audits']])
if __name__=='__main__':
    try: main()
    except (ValueError,OSError,sqlite3.Error,TypeError,KeyError) as e: sys.exit(f'Lab error: {e}')
