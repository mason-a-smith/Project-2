"""Combine the Project 1 funding gate with Project 2's allocation workflow."""
import csv
import math
from pathlib import Path

import engine
from ai_review import review_financing

ROOT = Path(__file__).resolve().parent
FUND_SIZE = 100_000_000
WULF_ISSUER_LIMIT = .08
RETURN_TARGET = .065
RESERVE_MINIMUM = .03
RISK_LIMIT = .065


def funding_case(limit):
    assumptions = dict(engine.BASE, project_debt_limit=limit)
    rows = engine.forecast(assumptions, strict=False)
    gaps = {r['period']: r['drivers']['funding_gap'] for r in rows}
    for r in rows:
        if max(abs(r['checks'][k]) for k in ('balance_gap', 'cash_flow_gap')) > 1e-6:
            raise ValueError('Statement reconciliation failed')
    feasible = max(gaps.values()) < 1e-6 and all(r['checks']['cash_headroom'] >= -1e-6 for r in rows)
    value = engine.value(rows, assumptions) if feasible else None
    return {'limit_m': limit, 'gaps_m': gaps, 'funded': feasible, 'valuation': value}


def _history():
    path = ROOT / 'evidence' / 'project2-prices.csv'
    with path.open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    dates = [r['date'] for r in rows]
    if len(rows) < 37 or dates != sorted(dates) or any(not r['SGOV'] or not r['ACWI'] for r in rows):
        raise ValueError('Project 2 monthly price history is incomplete or unordered.')
    returns = []
    for prev, cur in zip(rows, rows[1:]):
        returns.append({ticker: float(cur[ticker]) / float(prev[ticker]) - 1 for ticker in ('SGOV', 'ACWI')})
    return dates, returns


def _metrics(weights, returns):
    series = [sum(weights[t] * row[t] for t in ('SGOV', 'ACWI')) for row in returns]
    annual_return = sum(series) / len(series) * 12
    mean = sum(series) / len(series)
    vol = math.sqrt(sum((x - mean) ** 2 for x in series) / (len(series) - 1)) * math.sqrt(12)
    wealth = peak = 1.0
    drawdown = 0.0
    for ret in series:
        wealth *= 1 + ret
        peak = max(peak, wealth)
        drawdown = min(drawdown, wealth / peak - 1)
    return {'annualized_arithmetic_return': annual_return, 'annualized_volatility': vol,
            'maximum_drawdown': drawdown, 'periods': len(series)}


def evaluate_trade(case, wulf_pct, fixture_funded=False):
    """Compare a real proposed ACWI-funded trade with the historical Project 2 baseline."""
    if wulf_pct not in (.005, .01):
        raise ValueError('Trade size must be 0.5% or 1.0%.')
    dates, returns = _history()
    baseline = {'SGOV': .65, 'ACWI': .35}
    proposed = {'SGOV': .65, 'ACWI': .35 - wulf_pct, 'WULF': wulf_pct}
    base_metrics = _metrics(baseline, returns)
    checks = [
        {'name': 'Fully invested', 'measured': sum(proposed.values()), 'limit': 1.0,
         'pass': abs(sum(proposed.values()) - 1) <= 1e-12},
        {'name': 'Long only', 'measured': min(proposed.values()), 'limit': '>= 0',
         'pass': min(proposed.values()) >= 0},
        {'name': 'Expected return >= 6.5%', 'measured': 'Not tested (WULF dated returns unavailable)',
         'limit': RETURN_TARGET, 'pass': None},
        {'name': 'Reserve >= 3% (SGOV eligibility provisional)', 'measured': proposed['SGOV'],
         'limit': RESERVE_MINIMUM, 'pass': proposed['SGOV'] >= RESERVE_MINIMUM},
        {'name': 'Volatility <= 6.5%', 'measured': 'Not tested (WULF dated returns unavailable)',
         'limit': RISK_LIMIT, 'pass': None},
    ]
    # WULF is absent from the dated Project 2 price file; do not invent a historical risk series.
    downside_loss = FUND_SIZE * wulf_pct * .50
    impact = {
        'baseline_weights': {'SGOV': .65, 'ACWI': .35},
        'proposed_weights': proposed,
        'trade': {'sell': 'ACWI', 'sell_dollars': FUND_SIZE * wulf_pct,
                  'buy': 'WULF', 'buy_dollars': FUND_SIZE * wulf_pct},
        'fund_size': FUND_SIZE,
        'reserve_headroom_dollars': FUND_SIZE * (.65 - RESERVE_MINIMUM),
        'reserve_eligible_dollars_provisional': FUND_SIZE * .65,
        'issuer_exposure': {'WULF_pct': wulf_pct, 'WULF_dollars': FUND_SIZE * wulf_pct},
        'downside_scenario': {'WULF_return': -.50, 'ACWI_return': 0,
                              'baseline_loss_dollars': 0, 'proposed_loss_dollars': -downside_loss,
                              'incremental_loss_dollars': -downside_loss},
        'historical_metrics': {'baseline': base_metrics,
                               'proposed_volatility': 'Not tested', 'proposed_drawdown': 'Not tested',
                               'coverage': f"Project 2 monthly returns {dates[1]} to {dates[-1]}; WULF absent"},
        'mandate_checks': checks,
    }
    funded = bool(case['funded'] or fixture_funded)
    valuation = case['valuation']
    if fixture_funded and not case['funded']:
        # Synthetic test fixture substitutes available funding only; forecast and valuation remain real.
        valuation = engine.value(engine.forecast(dict(engine.BASE, project_debt_limit=5_000), strict=False),
                                 dict(engine.BASE, project_debt_limit=5_000))
    if not funded:
        block = {'gate': 'Funding', 'reason': 'Project 1 forecast has a positive funding gap; DCF withheld.'}
    elif valuation is None or valuation.get('equity_value', 0) <= 0:
        block = {'gate': 'Valuation', 'reason': 'Funded forecast does not support positive residual equity value.'}
    else:
        failed = next((c for c in checks if c['pass'] is False), None)
        unknown = next((c for c in checks if c['pass'] is None), None)
        block = ({'gate': 'Mandate', 'reason': failed['name']} if failed else
                 ({'gate': 'Mandate', 'reason': unknown['name']} if unknown else None))
    return {'wulf_pct': wulf_pct, 'impact': impact, 'funded': funded,
            'fixture_funded': fixture_funded, 'valuation': valuation,
            'first_block': block, 'trade_allowed': block is None}


def decide(route='saved', pasted=None, fixture_funded=False):
    review = review_financing(route, pasted)
    limits = [('Assumed $3.5bn', engine.BASE['project_debt_limit']),
               ('Evidence-supported', sum(r['amount'] for r in review))]
    cases = {name: funding_case(limit) for name, limit in limits}
    scenario_trades = {
        case_name: {label: evaluate_trade(case, pct) for label, pct in [('0.5% WULF', .005), ('1.0% WULF', .01)]}
        for case_name, case in cases.items()
    }
    trades = {'0.5% WULF': evaluate_trade(cases['Evidence-supported'], .005, fixture_funded),
              '1.0% WULF': evaluate_trade(cases['Evidence-supported'], .01, fixture_funded)}
    _, dated_returns = _history()
    reference = {'weights': {'SGOV': .65, 'ACWI': .35}, 'fund_size': FUND_SIZE,
                 'reserve_eligible_dollars_provisional': FUND_SIZE * .65,
                 'reserve_headroom_dollars': FUND_SIZE * (.65 - RESERVE_MINIMUM),
                 'historical_metrics': _metrics({'SGOV': .65, 'ACWI': .35}, dated_returns),
                 'wulf_downside_incremental_loss_dollars': 0}
    reference['mandate_checks'] = [
        {'name': 'Fully invested', 'measured': 1.0, 'limit': 1.0, 'pass': True},
        {'name': 'Long only', 'measured': 0.0, 'limit': '>= 0', 'pass': True},
        {'name': 'Expected return >= 6.5%',
         'measured': reference['historical_metrics']['annualized_arithmetic_return'],
         'limit': RETURN_TARGET,
         'pass': reference['historical_metrics']['annualized_arithmetic_return'] >= RETURN_TARGET},
        {'name': 'Reserve >= 3% (SGOV eligibility provisional)', 'measured': .65,
         'limit': RESERVE_MINIMUM, 'pass': .65 >= RESERVE_MINIMUM},
        {'name': 'Volatility <= 6.5%', 'measured': reference['historical_metrics']['annualized_volatility'],
         'limit': RISK_LIMIT,
         'pass': reference['historical_metrics']['annualized_volatility'] <= RISK_LIMIT},
    ]
    selected = trades['1.0% WULF']
    action = {'recommendation': 'Do not trade WULF today',
              'proposed_trade': selected['impact']['trade'],
              'first_block': selected['first_block'],
              'condition_to_reopen': 'Document eligible financing and positive residual equity value; then rerun mandate and portfolio checks.'}
    return {'cases': cases, 'review': review, 'follow_up': [r['reason'] for r in review if r['treatment'] == 'unresolved'],
            'portfolio_comparison': {'reference': 'Project 2 historical 65% SGOV / 35% ACWI',
                                     'reference_metrics': reference,
                                     'options': trades, 'recommended': '1.0% WULF',
                                     'financing_scenarios': scenario_trades},
            'portfolio_action': action,
            'system_use_verdict': {'verdict': 'REVISE', 'reason': 'Evidence guards and portfolio comparison support committee triage; live decision use still needs financing and valuation evidence.'}}
