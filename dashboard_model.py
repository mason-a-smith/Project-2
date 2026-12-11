"""Live slider calculations for the TeraWulf allocation decision dashboard."""
import math
from committee import FUND_SIZE, RETURN_TARGET, RESERVE_MINIMUM, RISK_LIMIT, _history, _metrics, funding_case
import engine

ISSUER_LIMIT = .08


def run_sensitivity(wacc, terminal_growth, direct_wulf_pct, indirect_wulf_share,
                    evidence_limit=0, wulf_return_pct=0.0):
    """Revalue WULF and compare the selected trade with an evidence-constrained ETF optimum."""
    if not .08 <= wacc <= .14 or not 0 <= terminal_growth <= .02 or wacc <= terminal_growth:
        raise ValueError('Use WACC 8–14%, terminal growth 0–2%, and WACC above growth.')
    if not 0 <= direct_wulf_pct <= .05 or not 0 <= indirect_wulf_share <= .20:
        raise ValueError('WULF target must be 0–5%; ACWI look-through assumption must be 0–20%.')
    if not -1.0 <= wulf_return_pct <= 2.0:
        raise ValueError('WULF one-year return scenario must be between -100% and +200%.')

    dates, returns = _history()
    assumed = dict(engine.BASE, project_debt_limit=engine.BASE['project_debt_limit'],
                   wacc=wacc, terminal_growth=terminal_growth)
    rows = engine.forecast(assumed, strict=False)
    funded_valuation = engine.value(rows, assumed) if funding_case(assumed['project_debt_limit'])['funded'] else None
    evidence_case = funding_case(evidence_limit)

    baseline = {'SGOV': .65, 'ACWI': .35}
    proposal = {'SGOV': .65, 'ACWI': .35 - direct_wulf_pct, 'WULF': direct_wulf_pct}
    indirect_pct_nav = proposal['ACWI'] * indirect_wulf_share
    total_wulf_pct = direct_wulf_pct + indirect_pct_nav
    baseline_indirect_pct = .35 * indirect_wulf_share
    baseline_loss = -FUND_SIZE * baseline_indirect_pct * .50
    proposal_loss = -FUND_SIZE * total_wulf_pct * .50
    sgov_return = _metrics({'SGOV': 1.0, 'ACWI': 0.0}, returns)['annualized_arithmetic_return']
    acwi_return = _metrics({'SGOV': 0.0, 'ACWI': 1.0}, returns)['annualized_arithmetic_return']

    def one_year_return(weight, wulf_return):
        return .65 * sgov_return + (.35 - weight) * acwi_return + weight * wulf_return

    return_cases = [-1.0, -.50, 0.0, .50, 1.0]
    return_by_weight = []
    for i in range(11):
        weight = i * .005
        value = one_year_return(weight, wulf_return_pct)
        return_by_weight.append({
            'direct_wulf_weight_pct': weight,
            'acwi_weight_pct': .35 - weight,
            'sell_acwi_dollars': FUND_SIZE * weight,
            'buy_wulf_dollars': FUND_SIZE * weight,
            'assumed_wulf_12m_return_pct': wulf_return_pct,
            'portfolio_12m_return_pct': value,
            'ending_value_dollars': FUND_SIZE * (1 + value),
        })
    return_scenarios = [
        {'direct_wulf_weight_pct': i * .005,
         **{f'wulf_{scenario:+.0%}': one_year_return(i * .005, scenario) for scenario in return_cases}}
        for i in range(11)
    ]
    selected_return = one_year_return(direct_wulf_pct, wulf_return_pct)
    checks = [
        {'name': 'Fully invested', 'value': sum(proposal.values()), 'threshold': '100%',
         'status': 'Pass' if math.isclose(sum(proposal.values()), 1, abs_tol=1e-12) else 'Fail'},
        {'name': 'Long only', 'value': min(proposal.values()), 'threshold': '>= 0%',
         'status': 'Pass' if min(proposal.values()) >= 0 else 'Fail'},
        {'name': 'Expected return >= 6.5%', 'value': 'Not tested: WULF dated returns unavailable',
         'threshold': '6.5%', 'status': 'Not tested'},
        {'name': 'SGOV reserve >= 3% (eligibility provisional)', 'value': proposal['SGOV'],
         'threshold': '3%', 'status': 'Pass' if proposal['SGOV'] >= .03 else 'Fail'},
        {'name': 'Annual volatility <= 6.5%', 'value': 'Not tested: WULF dated returns unavailable',
         'threshold': '6.5%', 'status': 'Not tested'},
        {'name': 'WULF direct + ACWI look-through <= 8%', 'value': total_wulf_pct,
         'threshold': '8%', 'status': 'Pass' if total_wulf_pct <= ISSUER_LIMIT else 'Fail'},
    ]
    if not evidence_case['funded']:
        first_block = {'gate': 'Funding', 'reason': 'Evidence-supported Project 1 financing is insufficient; DCF withheld.'}
    elif funded_valuation is None or funded_valuation['equity_value'] <= 0:
        first_block = {'gate': 'Valuation', 'reason': 'Funded-case residual equity value is not positive at these WACC/growth inputs.'}
    elif total_wulf_pct > ISSUER_LIMIT:
        first_block = {'gate': 'Mandate', 'reason': 'Direct plus modeled ACWI look-through WULF exposure exceeds the 8% pilot limit.'}
    else:
        first_block = {'gate': 'Mandate', 'reason': 'WULF return and risk history are unavailable; portfolio mandate cannot be verified.'}

    # Optimize only across the two funds with dated return coverage. Apply the selected
    # look-through exposure as an 8% single-issuer cap; WULF itself is not assigned invented returns.
    best = None
    max_acwi = min(.97, ISSUER_LIMIT / indirect_wulf_share) if indirect_wulf_share > 0 else .97
    for step in range(0, 101):
        acwi = step / 100
        if acwi > max_acwi + 1e-12:
            continue
        weights = {'SGOV': 1 - acwi, 'ACWI': acwi}
        metric = _metrics(weights, returns)
        checks_ok = (metric['annualized_arithmetic_return'] >= RETURN_TARGET
                     and metric['annualized_volatility'] <= RISK_LIMIT
                     and weights['SGOV'] >= RESERVE_MINIMUM)
        if checks_ok and (best is None or metric['annualized_volatility'] < best['metrics']['annualized_volatility']):
            best = {'weights': weights, 'metrics': metric}

    wacc_curve = []
    for rate_step in range(8, 15):
        rate = rate_step / 100
        valuation = engine.value(rows, assumed, wacc=rate, growth=terminal_growth)
        wacc_curve.append({'input': rate, 'equity_value_m': valuation['equity_value']})
    growth_curve = []
    for growth_step in range(0, 5):
        growth = growth_step / 200
        valuation = engine.value(rows, assumed, wacc=wacc, growth=growth)
        growth_curve.append({'input': growth, 'equity_value_m': valuation['equity_value']})

    portfolio_action = {
        'recommendation': ('No direct WULF trade selected' if direct_wulf_pct == 0
                           else 'Do not execute the selected WULF trade today'),
        'proposed_trade': {'sell': 'ACWI', 'sell_dollars': FUND_SIZE * direct_wulf_pct,
                           'buy': 'WULF', 'buy_dollars': FUND_SIZE * direct_wulf_pct},
        'first_block': ({'gate': 'No trade proposed', 'reason': 'The direct WULF slider is set to 0%.'}
                        if direct_wulf_pct == 0 else first_block),
        'condition_to_reopen': 'Resolve financing and valuation evidence, then provide WULF return/risk data and rerun mandate checks.',
        'trade_allowed': False,
    }
    return {
        'fund_size': FUND_SIZE,
        'valuation': {'wacc': wacc, 'terminal_growth': terminal_growth,
                      'assumed_funded_equity_value_m': funded_valuation['equity_value'],
                      'assumed_funded_value_per_share': funded_valuation['value_per_share'],
                      'evidence_funded': evidence_case['funded'], 'evidence_dcf': evidence_case['valuation'],
                      'wacc_curve': wacc_curve, 'growth_curve': growth_curve},
        'allocation': {'baseline': baseline, 'proposal': proposal, 'optimal_funds': best,
                       'trade_dollars': FUND_SIZE * direct_wulf_pct,
                       'reserve_headroom_dollars': FUND_SIZE * (.65 - RESERVE_MINIMUM),
                       'indirect_wulf_share_of_acwi': indirect_wulf_share,
                       'indirect_wulf_exposure_pct_nav': indirect_pct_nav,
                       'total_wulf_exposure_pct_nav': total_wulf_pct,
                       'issuer_cap_pct': ISSUER_LIMIT,
                       'baseline_scenario_loss_dollars': baseline_loss,
                       'proposal_scenario_loss_dollars': proposal_loss,
                       'incremental_scenario_loss_dollars': proposal_loss - baseline_loss,
                       'fund_historical_annualized_return_assumptions': {'SGOV': sgov_return, 'ACWI': acwi_return},
                       'selected_wulf_12m_return_scenario': wulf_return_pct,
                       'selected_portfolio_12m_return_scenario': selected_return,
                       'selected_portfolio_ending_value_dollars': FUND_SIZE * (1 + selected_return),
                       'return_by_weight': return_by_weight,
                       'return_scenarios_by_weight': return_scenarios,
                       'proposal_historical_volatility': 'Not tested',
                       'proposal_historical_drawdown': 'Not tested',
                       'historical_coverage': f'{dates[1]} to {dates[-1]}; {len(returns)} monthly returns'},
        'mandate_checks': checks,
        'first_block': first_block,
        'trade_allowed': False,
        'portfolio_action': portfolio_action,
        'optimal_portfolio_note': 'Evidence-constrained optimum uses SGOV and ACWI only. WULF is excluded because its return/risk history is absent and current funding/valuation gates fail.',
    }
