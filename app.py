"""Interactive Streamlit dashboard, modeled on the Project 2 Decision Studio."""
import importlib.util
if __name__ == '__main__':
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        _inside_streamlit = get_script_run_ctx(suppress_warning=True) is not None
    except ImportError:
        _inside_streamlit = False
    if not _inside_streamlit:
        import subprocess
        import sys
        from pathlib import Path
        if importlib.util.find_spec('streamlit') is None:
            raise SystemExit('Install dependencies with: python -m pip install -r requirements.txt')
        root = Path(__file__).resolve().parent
        raise SystemExit(subprocess.call([
            sys.executable, '-m', 'streamlit', 'run', str(root / 'app.py'),
            '--server.address', '127.0.0.1', '--server.port', '8501', '--server.headless', 'true'
        ], cwd=root))

import importlib.util
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from ai_review import ROOT
from committee import FUND_SIZE, _history, _metrics, decide
from dashboard_model import run_sensitivity

st.set_page_config(page_title='TeraWulf portfolio decision studio', page_icon='📊', layout='wide')
st.title('Investment Committee | TeraWulf Allocation Studio')
st.caption('Project 1 financing and valuation joined to Project 2’s dated fund portfolio workflow.')
st.info('I used OpenAI Codex to integrate the corporate forecast, review financing evidence and build this interactive portfolio analysis. The financing review can replay the documented AI analysis or call Purdue GenAI Studio.')
st.info('The analysis and the decision are mine, Mason Smith. This is education, not investment advice.')

with st.sidebar:
    st.header('Live assumptions')
    wacc_pct = st.slider('WACC', 8.0, 14.0, 10.0, 0.5, format='%.1f%%')
    growth_pct = st.slider('Terminal growth', 0.0, 2.0, 2.0, 0.5, format='%.1f%%')
    direct_pct = st.slider('Proposed direct WULF allocation', 0.0, 5.0, 1.0, 0.5, format='%.1f%%')
    indirect_pct = st.slider('Assumed WULF share embedded in ACWI', 0.0, 20.0, 0.0, 1.0, format='%.0f%%')
    wulf_return_pct = st.slider('WULF one-year return scenario', -100, 200, 0, 10, format='%d%%')
    st.caption('Indirect exposure is an editable look-through assumption, not verified ACWI holdings. WULF historical returns are not present in the Project 2 dataset.')
    st.caption('The return slider is a scenario assumption, not a forecast. The return-by-weight table compares losses, flat, and gains.')

    st.divider()
    st.subheader('Financing evidence review')
    if 'committee_report' not in st.session_state:
        st.session_state.committee_report = decide()
    replay = json.loads((ROOT / 'evidence/manual-review.json').read_text(encoding='utf-8'))
    with st.form('financing_review'):
        route = st.selectbox('Review route', ['saved', 'purdue', 'paste'],
                             format_func=lambda x: {'saved':'Replay documented AI review',
                                                    'purdue':'Call Purdue GenAI Studio',
                                                    'paste':'Validate pasted AI output'}[x])
        pasted = st.text_area('AI response JSON (paste route)', height=110)
        if st.form_submit_button('Update financing case'):
            try:
                st.session_state.committee_report = decide(route, pasted)
                st.success('Financing review validated.')
            except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
                st.error(f'Decision withheld: {exc}')
    with st.expander('Exact review prompt'):
        st.code(replay['prompt'], language='text')
    st.caption('For the Purdue route, set PURDUE_GENAI_KEY and PURDUE_GENAI_MODEL before launch. Keep keys out of files.')

report = st.session_state.committee_report
limit = sum(row['amount'] for row in report['review'])
model = run_sensitivity(wacc_pct / 100, growth_pct / 100, direct_pct / 100,
                        indirect_pct / 100, evidence_limit=limit,
                        wulf_return_pct=wulf_return_pct / 100)
allocation = model['allocation']
valuation = model['valuation']
action = model['portfolio_action']
optimal = allocation['optimal_funds']

st.subheader('Committee action')
trade = action['proposed_trade']['buy_dollars']
if trade:
    st.markdown(f"**{action['recommendation']}.** What-if trade: sell **${trade:,.0f} ACWI** and buy **${trade:,.0f} WULF** in the $100 million simulation.")
else:
    st.markdown(f"**{action['recommendation']}.** Hold the current fund mix.")
if trade:
    st.error(f"**First block: {action['first_block']['gate']}.** {action['first_block']['reason']}")
else:
    st.info(action['first_block']['reason'])
st.markdown(f"**System-use verdict: {report['system_use_verdict']['verdict']}** — {report['system_use_verdict']['reason']}")

metric_cols = st.columns(5)
metric_cols[0].metric('Assumed-funded DCF equity', f"${valuation['assumed_funded_equity_value_m']:,.0f}m",
                      help='Sensitivity uses the historical assumed $3.5bn facility. It is not a verified commitment.')
metric_cols[1].metric('WULF 12-month scenario', f"{wulf_return_pct:+d}%",
                      help='User-selected scenario, not a prediction of WULF actual return.')
metric_cols[2].metric('Portfolio 12-month scenario', f"{allocation['selected_portfolio_12m_return_scenario']:.2%}",
                      delta=f"${allocation['selected_portfolio_ending_value_dollars']:,.0f} ending value")
metric_cols[3].metric('WULF look-through exposure', f"{allocation['total_wulf_exposure_pct_nav']:.2%}",
                      help='Direct proposed WULF plus the selected ACWI look-through assumption.')
metric_cols[4].metric('SGOV reserve headroom', f"${allocation['reserve_headroom_dollars']:,.0f}",
                      help='SGOV reserve eligibility remains provisional; headroom is above the 3% modeled minimum.')

st.subheader('Allocation comparison')
base = allocation['baseline']
proposal = allocation['proposal']
st.info(f"Your slider sets direct WULF to {direct_pct:.1f}% (${trade:,.0f}); ACWI falls to {proposal['ACWI']:.1%}. This changes the selected what-if row. The evidence-constrained optimum is calculated only over SGOV and ACWI because WULF has no dated return/risk series and is blocked by the current funding evidence.")
if optimal:
    optimum_weights = optimal['weights']
    optimal_row = {'Portfolio':'Evidence-constrained ETF optimum', 'SGOV':optimum_weights['SGOV'],
                   'ACWI':optimum_weights['ACWI'], 'Direct WULF':0.0}
    st.success(f"Lowest-risk eligible fund mix: **{optimum_weights['SGOV']:.0%} SGOV / {optimum_weights['ACWI']:.0%} ACWI / 0% WULF**. It satisfies the selected return, reserve, risk and look-through issuer rules on available dated data.")
else:
    optimal_row = {'Portfolio':'Evidence-constrained optimum', 'SGOV':0.0,'ACWI':0.0,'Direct WULF':0.0}
    st.warning('No SGOV/ACWI mix passes all current return, reserve, volatility and indirect issuer limits. WULF return and risk are not estimated.')
chart_rows = [
    {'Portfolio':'Project 2 reference 65/35','SGOV':base['SGOV'],'ACWI':base['ACWI'],'Direct WULF':0.0},
    {'Portfolio':'Selected slider proposal','SGOV':proposal['SGOV'],'ACWI':proposal['ACWI'],'Direct WULF':proposal['WULF']},
    optimal_row,
]
st.bar_chart(pd.DataFrame(chart_rows).set_index('Portfolio'), stack=True, height=320)
st.markdown('**Direct WULF weight by portfolio (%)**')
direct_chart = pd.DataFrame([
    {'Portfolio':'Project 2 reference','Direct WULF (%)':0.0},
    {'Portfolio':'Selected slider proposal','Direct WULF (%)':direct_pct},
    {'Portfolio':'Evidence-constrained optimum','Direct WULF (%)':0.0},
]).set_index('Portfolio')
st.bar_chart(direct_chart, height=200)
st.subheader('One-year portfolio return across WULF allocations')
st.caption('Each line changes only WULF’s one-year return scenario; no probability is assigned to any line. SGOV and ACWI use their annualized arithmetic averages from Project 2’s 60 monthly returns. ACWI stays at its observed aggregate fund estimate because WULF-specific look-through returns are unavailable; the indirect-exposure slider affects exposure and stress tests, not this return estimate. These are scenario estimates, not forecasts or guarantees.')
scenario_chart = pd.DataFrame(allocation['return_scenarios_by_weight']).set_index('direct_wulf_weight_pct')
scenario_chart.index = [f'{v:.1%}' for v in scenario_chart.index]
scenario_chart.columns = [c.replace('wulf_', 'WULF ').replace('+', '+') for c in scenario_chart.columns]
scenario_chart = scenario_chart * 100
st.line_chart(scenario_chart, height=300)
returns_table = pd.DataFrame(allocation['return_by_weight'])
returns_table['direct_wulf_weight_pct'] = returns_table['direct_wulf_weight_pct'].map(lambda v:f'{v:.1%}')
returns_table['acwi_weight_pct'] = returns_table['acwi_weight_pct'].map(lambda v:f'{v:.1%}')
returns_table['sell_acwi_dollars'] = returns_table['sell_acwi_dollars'].map(lambda v:f'${v:,.0f}')
returns_table['buy_wulf_dollars'] = returns_table['buy_wulf_dollars'].map(lambda v:f'${v:,.0f}')
returns_table['assumed_wulf_12m_return_pct'] = returns_table['assumed_wulf_12m_return_pct'].map(lambda v:f'{v:+.0%}')
returns_table['portfolio_12m_return_pct'] = returns_table['portfolio_12m_return_pct'].map(lambda v:f'{v:.2%}')
returns_table['ending_value_dollars'] = returns_table['ending_value_dollars'].map(lambda v:f'${v:,.0f}')
returns_table = returns_table.rename(columns={
    'direct_wulf_weight_pct':'Direct WULF', 'acwi_weight_pct':'ACWI remaining',
    'sell_acwi_dollars':'Sell ACWI', 'buy_wulf_dollars':'Buy WULF',
    'assumed_wulf_12m_return_pct':'WULF scenario',
    'portfolio_12m_return_pct':'Portfolio return', 'ending_value_dollars':'Ending value',
})
with st.expander('Return table for every 0.5% WULF allocation step', expanded=True):
    st.dataframe(returns_table, hide_index=True, width='stretch')
compare_left, compare_right = st.columns([1.4, 1])
with compare_left:
    rows = [
        {'Portfolio':'Project 2 reference 65/35', 'SGOV':base['SGOV'], 'ACWI':base['ACWI'], 'Direct WULF':0.0,
         'Total WULF exposure':base['ACWI'] * allocation['indirect_wulf_share_of_acwi'],
         'WULF -50% loss ($)':-allocation['baseline_scenario_loss_dollars']},
        {'Portfolio':'Selected slider proposal', 'SGOV':proposal['SGOV'], 'ACWI':proposal['ACWI'], 'Direct WULF':proposal['WULF'],
         'Total WULF exposure':allocation['total_wulf_exposure_pct_nav'],
         'WULF -50% loss ($)':-allocation['proposal_scenario_loss_dollars']},
    ]
    if optimal:
        rows.append({'Portfolio':'Evidence-constrained ETF optimum', 'SGOV':optimum_weights['SGOV'],
                     'ACWI':optimum_weights['ACWI'], 'Direct WULF':0.0,
                     'Total WULF exposure':optimum_weights['ACWI'] * allocation['indirect_wulf_share_of_acwi'],
                     'WULF -50% loss ($)':FUND_SIZE * optimum_weights['ACWI'] * allocation['indirect_wulf_share_of_acwi'] * .50})
    table = pd.DataFrame(rows)
    for col in ('SGOV','ACWI','Direct WULF','Total WULF exposure'):
        table[col] = table[col].map(lambda v:f'{v:.2%}')
    table['WULF -50% loss ($)'] = table['WULF -50% loss ($)'].map(lambda v:f'${v:,.0f}')
    st.dataframe(table, hide_index=True, width='stretch')
    st.caption('“Optimal” means lowest historical volatility among SGOV/ACWI mixes passing the 6.5% return, 3% reserve and 6.5% volatility limits, plus the 8% WULF look-through cap. The optimizer excludes direct WULF because dated return and risk inputs are unavailable.')
    st.caption('The 8% single-issuer limit is an inherited illustrative portfolio rule applied to direct WULF plus the user-entered ACWI look-through assumption. It does not establish ACWI’s actual WULF holdings.')
with compare_right:
    st.metric('Direct trade', f"${trade:,.0f}", f"{direct_pct:.1f}% of NAV")
    st.metric('Indirect WULF through ACWI', f"{allocation['indirect_wulf_exposure_pct_nav']:.2%} of NAV",
              f"{indirect_pct:.0f}% assumed ACWI look-through")
    st.metric('Remaining 8% issuer capacity', f"{max(0, allocation['issuer_cap_pct']-allocation['total_wulf_exposure_pct_nav']):.2%}")
    st.caption(f"Under the separate WULF -50% / rest-of-ACWI-flat stress: selected portfolio loses ${-allocation['proposal_scenario_loss_dollars']:,.0f}; reference loses ${-allocation['baseline_scenario_loss_dollars']:,.0f}; incremental loss is ${-allocation['incremental_scenario_loss_dollars']:,.0f}.")

st.subheader('WULF valuation sensitivity')
st.caption('WACC and terminal growth update Project 1’s DCF live. This chart uses the assumed funded case; actual evidence-supported financing remains shown separately below.')
dcf_cols = st.columns(2)
with dcf_cols[0]:
    wacc_data = pd.DataFrame(valuation['wacc_curve']).set_index('input')
    wacc_data.index = [f'{v:.0%}' for v in wacc_data.index]
    st.markdown(f"**Uncapped equity value across WACC** (terminal growth fixed at {growth_pct:.1f}%)")
    st.line_chart(wacc_data, height=280, y='equity_value_m')
with dcf_cols[1]:
    growth_data = pd.DataFrame(valuation['growth_curve']).set_index('input')
    growth_data.index = [f'{v:.1%}' for v in growth_data.index]
    st.markdown(f"**Uncapped equity value across terminal growth** (WACC fixed at {wacc_pct:.1f}%)")
    st.line_chart(growth_data, height=280, y='equity_value_m')

st.subheader('Historical portfolio risk and mandate checks')
if optimal:
    stats = optimal['metrics']
    st_cols = st.columns(4)
    st_cols[0].metric('Optimized ETF annual return', f"{stats['annualized_arithmetic_return']:.2%}")
    st_cols[1].metric('Optimized ETF annual volatility', f"{stats['annualized_volatility']:.2%}")
    st_cols[2].metric('Optimized ETF max drawdown', f"{stats['maximum_drawdown']:.2%}")
    st_cols[3].metric('Monthly return observations', str(stats['periods']))
    scatter = pd.DataFrame([
        {'Portfolio':'Project 2 reference', 'Volatility':_metrics(base, _history()[1])['annualized_volatility'],
         'Return':_metrics(base, _history()[1])['annualized_arithmetic_return']},
        {'Portfolio':'ETF-only optimum', 'Volatility':stats['annualized_volatility'],
         'Return':stats['annualized_arithmetic_return']},
    ]).set_index('Portfolio')
    st.scatter_chart(scatter, x='Volatility', y='Return', height=280)
    st.caption('Risk and return use Project 2’s 60 monthly ETF observations. The proposed WULF mix’s historical volatility, drawdown and expected return are Not tested.')
    check_rows = []
    for check in model['mandate_checks']:
        value = check['value']
        if isinstance(value, (int, float)):
            value = f'{value:.2%}'
        check_rows.append({**check, 'value': str(value)})
    st.dataframe(pd.DataFrame(check_rows), hide_index=True, width='stretch')

with st.expander('Funding, valuation and changed-input drill-down'):
    st.markdown('The historical financing change replaces the assumed $3.5bn limit with $0 of evidence-admitted incremental financing. The same 1% WULF proposal moves from a valuation block in the assumed-funded case to a funding block in the evidence-supported case.')
    st.dataframe(pd.DataFrame([
        {'Case':name,'Incremental limit ($m)':case['limit_m'],
         'Peak funding gap ($m)':max(case['gaps_m'].values()),
         'Equity value ($m)':f"{case['valuation']['equity_value']:,.1f}" if case['valuation'] else 'DCF withheld',
         'Funded':case['funded']}
        for name,case in report['cases'].items()
    ]), hide_index=True, width='stretch')
    st.markdown('**Evidence review**')
    sources = json.loads((ROOT / 'evidence/financing.json').read_text(encoding='utf-8'))
    for item in report['review']:
        source = next(x for x in sources if x['id'] == item['id'])
        st.markdown(f"[{source['section']}]({source['source']}) · {item['treatment']} · ${item['amount']:,.1f}m counted. {item['reason']}")
    if report['follow_up']:
        st.markdown('**Follow-up evidence**')
        for item in report['follow_up']:
            st.write('• ' + item)

st.caption('Source window: Project 2 monthly ETF returns, October 2021–September 2026. WULF market-return data are not part of that file. WACC, terminal growth and ACWI look-through inputs are scenario controls; slider outputs do not alter the locked changed-input record.')
