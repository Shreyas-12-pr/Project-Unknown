"""Illustrative commercial sensitivity. No billing integration."""
import json
from lab import read

def evaluate(b,stress):
    fields='monthly_units monthly_fixed minimum_invoice price_per_unit months client_setup pilot_fee hours hourly_cost support_cost sales_cost interviews partners paid_pilots'.split()
    if any(type(b[k])!=int or b[k]<0 for k in fields) or not b['monthly_units'] or not b['months']:
        raise ValueError('Use nonnegative integer assumptions and positive months and volume')
    if type(b['independent_replay'])!=bool or type(b['assumptions_only'])!=bool:
        raise ValueError('Use boolean evidence flags')
    def invoice(units):return max(b['minimum_invoice'],b['monthly_fixed']+units*b['price_per_unit'])
    gross=invoice(b['monthly_units'])
    out=[]
    for units in sorted(set([stress['cost'],b['monthly_units'],90,80])):
        rebill=invoice(units)
        out.append(dict(units=units,monthly_invoice=rebill,
                 client_net=(gross-rebill)*b['months']-b['client_setup']-b['pilot_fee']))
    blockers=[k for k,v in [('illustrative inputs',b['assumptions_only']),('independent test missing',not b['independent_replay']),
        ('interviews below 5',b['interviews']<5),('partners below 2',b['partners']<2),('no paid pilot',not b['paid_pilots'])] if v]
    contribution=b['pilot_fee']-b['hours']*b['hourly_cost']-b['support_cost']-b['sales_cost']
    if contribution<=0: blockers.append('nonpositive seller contribution')
    if next(r for r in out if r['units']==stress['cost'])['client_net']<=0: blockers.append('nonpositive client benefit')
    return dict(currency=b['currency'],seller_contribution_before_overhead=contribution,
        scenarios=out,blockers=blockers,decision='Hold expansion' if blockers else 'Manual review required')
if __name__=='__main__':
    print(json.dumps(evaluate(read('business.json')[0],read('evidence/stress.json')[0]),indent=2))
