"""Offline telemetry selection experiment. Python 3.10+."""
import json, sys
from pathlib import Path
from itertools import combinations

def run(data):
    signals=data["signals"]
    if not isinstance(signals,dict) or not 1<=len(signals)<=16:
        raise ValueError("Supply 1 to 16 named signals")
    names=list(signals)
    for name,s in signals.items():
        if not name or not isinstance(s,list) or len(s)!=2 or not isinstance(s[0],str) or not s[0] or type(s[1])!=int or s[1]<=0:
            raise ValueError("Each signal needs [source, positive integer cost]")
    train,test=data["train"],data["holdout"]
    if not isinstance(train,list) or not train or not isinstance(test,list) or len(train)+len(test)>200:
        raise ValueError("Supply training and holdout lists, up to 200 total records")
    rows=train+test
    ids=set()
    for r in rows:
        if (not isinstance(r,list) or len(r)!=len(names)+2 or
            not all(isinstance(x,str) and x for x in r[:2]) or r[0] in ids or
            any(type(x) not in (str,int) for x in r[2:])):
            raise ValueError("Check unique string IDs, labels and complete string/integer readings")
        ids.add(r[0])
    sources,costs=zip(*signals.values())
    idx=range(len(names))
    def pairs(records):
        for a,b in combinations(records,2):
            if a[1]!=b[1]:
                yield (a[0],b[0]),sum(1<<i for i in idx if a[i+2]!=b[i+2])
    training=list(pairs(train))
    if not training: raise ValueError("Need two distinct training labels")
    ids_test={r[0] for r in test}
    unseen=[p for p in pairs(rows) if any(x in ids_test for x in p[0])]
    def groups(mask):
        return {sources[i] for i in idx if mask>>i&1}
    def failures(mask,ps):
        bad=[]
        for pair,diff in ps:
            g=groups(mask&diff)
            if len(g)<2:
                bad.append(dict(pair=pair,indistinguishable_if_lost=next(iter(g),"already identical")))
        return dict(checked=len(ps),failures=len(bad),examples=bad[:5])
    full=(1<<len(names))-1
    result=dict(all_cost=sum(costs),all_train=failures(full,training),all_holdout=failures(full,unseen))
    if result["all_train"]["failures"]:
        return dict(result,status="INFEASIBLE on training")
    # For every record pair remove each possible failed source in turn.
    # Each residual difference set must intersect the chosen signals.
    drop={s:sum(1<<i for i in idx if sources[i]==s) for s in set(sources)}
    rules=sorted({d&~m for d in {x for _,x in training} for m in drop.values()},key=int.bit_count)
    def price(mask):
        return sum(costs[i] for i in idx if mask>>i&1)
    best=min((price(m),m.bit_count(),m) for m in range(1,full+1) if all(m&r for r in rules))[2]
    audit=failures(best,unseen)
    status="BLOCKED on holdout" if audit["failures"] else ("REVIEW only" if unseen else "NO holdout evidence")
    if audit["failures"] and not result["all_holdout"]["failures"]:
        extra={d&~m for _,d in unseen for m in drop.values() if not d&~m&best}
        add=min((price(m),m) for m in range(full+1) if not m&best and all(m&r for r in extra))[1]
        result["retrospective_repair"]=dict(add=[names[i] for i in idx if add>>i&1],
            total_cost=price(best|add),replay=failures(best|add,training+unseen),
            warning="Fitted to all examples. Requires fresh independent data.")
    return dict(result,status=status,selected=[names[i] for i in idx if best>>i&1],
                model_cost=price(best),train=failures(best,training),holdout=audit)

if __name__=="__main__":
    try:
        data=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else "sample.json").read_text(encoding="utf8"))
        report=run(data)
        print(json.dumps(report,indent=2))
        sys.exit(0 if report['status']=="REVIEW only" else 2)
    except (OSError,ValueError,KeyError,TypeError) as e:
        sys.exit(f"Input error: {e}")
