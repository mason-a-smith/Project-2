"""Run the repaired Project 1 forecast and Project 2 Candidate A together."""
import engine
import mandate
from ai_review import review_financing


def funding_case(limit):
    assumptions = dict(engine.BASE, project_debt_limit=limit)
    rows = engine.forecast(assumptions, strict=False)
    gaps = {r['period']:r['drivers']['funding_gap'] for r in rows}
    for r in rows:
        if max(abs(r['checks'][k]) for k in ('balance_gap','cash_flow_gap'))>1e-6:
            raise ValueError('Statement reconciliation failed')
    feasible = max(gaps.values())<1e-6 and all(r['checks']['cash_headroom']>=-1e-6 for r in rows)
    value = engine.value(rows, assumptions) if feasible else None
    return {'limit_m':limit,'gaps_m':gaps,'funded':feasible,'valuation':value}


def monitor(case, weights):
    if case['funded'] != (case['valuation'] is not None):
        raise ValueError('Conflicting funding and valuation signals. Stop committee release.')
    checks = mandate.evaluate(weights)
    if not all(passed for label, value, passed in checks):
        status = 'Mandate exception required'
    elif case['funded']:
        status = 'Routine valuation watch'
    else:
        status = 'Funding review required'
    return {'status':status,'checks':checks,'direct_wulf_pct':weights.get('WULF',0),
            'weights_pct':dict(weights)}


def decide(route='saved', pasted=None):
    review = review_financing(route,pasted)
    cases = {}
    for name, limit in [('Assumed',engine.BASE['project_debt_limit']),('Evidence-supported',sum(r['amount'] for r in review))]:
        case = funding_case(limit)
        cases[name] = {**case,**monitor(case,mandate.CANDIDATES['A'])}
    return {'cases':cases,'review':review,'follow_up':[r['reason'] for r in review if r['treatment']=='unresolved']}
