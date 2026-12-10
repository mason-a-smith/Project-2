"""Local committee workbench. Start with python -B app.py."""
import argparse
import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import parse_qs
from ai_review import ROOT
from committee import decide


def esc(value):
    return html.escape(str(value))


def render(report=None, problem=None):
    page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Foundation committee | WULF allocation</title>
<style>body{background:#f4f3ed;color:#18332e;font:16px/1.5 system-ui;margin:0}main{max-width:1100px;margin:auto;padding:3vw}h1,h2{font-family:Georgia,serif}section,details,form{background:white;padding:1rem 1.4rem;margin:1rem 0;border-top:3px solid #376857}table{border-collapse:collapse;width:100%}td,th{padding:.45rem;text-align:left;border-bottom:1px solid #ccd6cf}textarea{width:98%}button,select{padding:.55rem}.muted{color:#596963;font-size:.92em}</style><main>
<h1>Foundation committee | WULF allocation decision</h1><p>Project 2 reference portfolio · Project 1 financing and valuation · $100 million simulated fund</p>
<form method="post"><label>Financing evidence review <select name="route"><option value="saved">Replay documented AI review</option><option value="purdue">Run Purdue API</option><option value="paste">Validate pasted AI output</option></select></label> <button>Evaluate decision</button>
<details><summary>Manual AI protocol and response field</summary><pre>"""
    replay = json.loads((ROOT / 'evidence/manual-review.json').read_text(encoding='utf-8'))
    page += esc(replay['prompt']) + '</pre><textarea name="pasted" rows="6" aria-label="AI response"></textarea></details></form>'
    if problem:
        return page + '<section><b>Decision withheld.</b> ' + esc(problem) + '</section></main></html>'
    action = report['portfolio_action']
    verdict = report['system_use_verdict']
    page += f"<section><h2>Portfolio action: {esc(action['recommendation'])}</h2><p>Sell {action['proposed_trade']['sell_dollars']:,.0f} of {esc(action['proposed_trade']['sell'])}; buy {action['proposed_trade']['buy_dollars']:,.0f} of {esc(action['proposed_trade']['buy'])}.</p><p>First condition blocking trade: <b>{esc(action['first_block']['gate'])}</b> — {esc(action['first_block']['reason'])}</p><p>Reopen when: {esc(action['condition_to_reopen'])}</p></section>"
    page += '<section><h2>Allocation comparison</h2><p>Reference: 65% SGOV / 35% ACWI. Portfolio impact is computed for both proposals even when a gate blocks execution.</p><table><tr><th>Option</th><th>Trade</th><th>WULF exposure</th><th>Reserve headroom</th><th>WULF -50%, ACWI flat: added loss</th><th>Historical risk / drawdown</th><th>First block</th></tr>'
    ref = report['portfolio_comparison']['reference_metrics']; rm = ref['historical_metrics']
    page += (f"<tr><td>Reference 65/35</td><td>None</td><td>0%</td>"
             f"<td>${ref['reserve_headroom_dollars']:,.0f}; SGOV $65m provisional</td><td>$0</td>"
             f"<td>Vol {rm['annualized_volatility']:.2%}; max drawdown {rm['maximum_drawdown']:.2%}</td><td>Reference</td></tr>")
    for name, option in report['portfolio_comparison']['options'].items():
        i = option['impact']; sc = i['downside_scenario']; metrics = i['historical_metrics']
        block = option['first_block']
        page += (f"<tr><td>{esc(name)}</td><td>Sell ACWI ${i['trade']['sell_dollars']:,.0f}; buy WULF ${i['trade']['buy_dollars']:,.0f}</td>"
                 f"<td>{i['issuer_exposure']['WULF_pct']:.1%} (${i['issuer_exposure']['WULF_dollars']:,.0f})</td>"
                 f"<td>${i['reserve_headroom_dollars']:,.0f}; SGOV $65m eligibility provisional</td>"
                 f"<td>${sc['incremental_loss_dollars']:,.0f}</td><td>Baseline vol {metrics['baseline']['annualized_volatility']:.2%}; baseline max drawdown {metrics['baseline']['maximum_drawdown']:.2%}; proposal: Not tested</td>"
                 f"<td>{esc(block['gate'] if block else 'No block')}</td></tr>")
    page += '</table><p>Proposed WULF historical volatility and drawdown are Not tested because WULF is not in Project 2’s dated return file. SGOV reserve eligibility remains provisional.</p>'
    page += '<details><summary>Reference portfolio mandate checks</summary><ul>'
    for check in ref['mandate_checks']:
        measured = f"{check['measured']:.2%}" if isinstance(check['measured'], (int, float)) else check['measured']
        page += f"<li>{esc(check['name'])}: {esc(measured)} — {'Pass' if check['pass'] else 'Fail'}</li>"
    page += '</ul></details>'
    scenario_gates = report['portfolio_comparison']['financing_scenarios']
    page += (f"<p>Same 1% allocation, financing gate effect: at the assumed $3.5bn limit the first block is "
             f"<b>{esc(scenario_gates['Assumed $3.5bn']['1.0% WULF']['first_block']['gate'])}</b>; "
             f"at evidence-supported $0 it is <b>{esc(scenario_gates['Evidence-supported']['1.0% WULF']['first_block']['gate'])}</b>. "
             "The $1m ACWI-for-WULF trade and its $500,000 downside impact are unchanged.</p>")
    for name, option in report['portfolio_comparison']['options'].items():
        page += f"<details><summary>{esc(name)} mandate checks and gate</summary><ul>"
        for check in option['impact']['mandate_checks']:
            measured = f"{check['measured']:.2%}" if isinstance(check['measured'], (int, float)) else check['measured']
            result = 'Pass' if check['pass'] is True else ('Fail' if check['pass'] is False else 'Not tested')
            page += f"<li>{esc(check['name'])}: {esc(measured)} — {result}</li>"
        page += f"</ul><p>First block: {esc(option['first_block']['gate'])} — {esc(option['first_block']['reason'])}</p></details>"
    page += f"</section><section><h2>System-use verdict: {esc(verdict['verdict'])}</h2><p>{esc(verdict['reason'])}</p></section>"
    page += '<details><summary>Financing evidence and valuation drill-down</summary>'
    page += '<h3>Historical $3.5bn versus evidence-supported financing</h3><table><tr><th>Case</th><th>Limit</th><th>Peak gap / period</th><th>Residual equity</th></tr>'
    for name, case in report['cases'].items():
        gaps = case['gaps_m']; peak = max(gaps.values()); period = max(gaps, key=gaps.get) if peak else 'none'; val = case['valuation']
        page += f"<tr><td>{esc(name)}</td><td>${case['limit_m']:,.1f}m</td><td>${peak:,.1f}m / {esc(period)}</td><td>{f'${val["equity_value"]:,.1f}m' if val else 'DCF withheld'}</td></tr>"
    page += '</table><p>Historical changed-input result: reducing incremental financing from $3.5bn to the $0 amount admitted by the evidence packet creates funding gaps and withholds the DCF. In this workflow that change moves the 0.5% and 1% proposals from the valuation gate to the funding gate; proposed portfolio impacts remain visible.</p><h3>Evidence review</h3>'
    sources = json.loads((ROOT / 'evidence/financing.json').read_text(encoding='utf-8'))
    for item in report['review']:
        source = next(s for s in sources if s['id'] == item['id'])
        page += f"<p><a href='{esc(source['source'])}'>{esc(source['section'])}</a> · {esc(item['treatment'])} · {item['amount']:g} counted. {esc(item['reason'])}</p>"
    if report['follow_up']:
        page += '<h3>Follow-up evidence</h3><ul>' + ''.join('<li>' + esc(x) + '</li>' for x in report['follow_up']) + '</ul>'
    return page + '</details></main></html>'


class Handler(BaseHTTPRequestHandler):
    def respond(self, route, pasted=None):
        try:
            content = render(decide(route, pasted))
            status = 200
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            content = render(problem=str(exc)); status = 422
        data = content.encode()
        self.send_response(status); self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)

    def do_GET(self):
        if self.path != '/': return self.send_error(404)
        self.respond('saved')

    def do_POST(self):
        if self.path != '/': return self.send_error(404)
        size = int(self.headers.get('Content-Length', 0))
        if not 0 <= size <= 65536: return self.send_error(413)
        fields = parse_qs(self.rfile.read(size).decode())
        self.respond(fields.get('route', ['saved'])[0], fields.get('pasted', [''])[0])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--port', type=int, default=8766)
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as server:
        print(f'Open http://127.0.0.1:{server.server_port}/', flush=True); server.serve_forever()
