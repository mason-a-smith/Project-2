"""Local committee workbench. Start with python app.py."""
import argparse
import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import parse_qs
from committee import decide
from ai_review import ROOT


def esc(value):
    return html.escape(str(value))


def render(report=None, problem=None):
    page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Foundation committee | TeraWulf</title>
<style>body{background:#f4f3ed;color:#18332e;font:17px/1.5 'Source Sans 3',system-ui;margin:0}main{max-width:1000px;margin:auto;padding:3vw}h1,h2{font-family:Georgia,serif}section,details,form{background:white;padding:1rem 1.4rem;margin:1rem 0;border-top:3px solid #376857}table{border-collapse:collapse;width:100%}td,th{padding:.45rem;text-align:left;border-bottom:1px solid #ccd6cf}textarea{width:98%}button,select{padding:.55rem}pre{white-space:pre-wrap}</style><main>
<h1>TeraWulf funding decision</h1><p>Foundation committee · October 19, 2026 evidence cutoff · USD millions</p>
<form method="post"><label>Financing evidence review <select name="route"><option value="saved">Replay documented AI review</option><option value="purdue">Run Purdue API</option><option value="paste">Validate pasted AI output</option></select></label> <button>Evaluate decision</button>
<details><summary>Manual protocol and response field</summary><p>Use the prompt below in the chosen assistant. Paste its complete JSON output and select the paste option.</p><pre>"""
    replay=json.loads((ROOT/'evidence/manual-review.json').read_text(encoding='utf-8'))
    page += esc(replay['prompt'])+'</pre><textarea name="pasted" rows="6" aria-label="AI response"></textarea></details></form>'
    if problem:
        return page+'<section><b>Decision withheld.</b> '+esc(problem)+'</section></main></html>'
    current=report['cases']['Evidence-supported']
    page+='<section><h2>'+esc(current['status'])+'</h2><p>Keep direct WULF at 0%. Require a dated financing plan and a refreshed valuation before reconsideration. <b>System vote: revise</b> before live decision use. Use this version for committee triage.</p></section>'
    page+='<section><h2>Same construction plan, different debt limit</h2><table><tr><th>Case</th><th>Limit</th><th>Peak gap / period</th><th>Residual equity</th><th>Watch status</th></tr>'
    for name,case in report['cases'].items():
        gaps=case['gaps_m']; peak=max(gaps.values()); period=max(gaps,key=gaps.get) if peak else 'none'
        value=case['valuation']; equity=f"{value['equity_value']:,.1f}" if value else 'DCF withheld'
        page+=f"<tr><td>{name}</td><td>{case['limit_m']:,.1f}</td><td>{peak:,.1f} / {period}</td><td>{equity}</td><td>{case['status']}</td></tr>"
    page+='</table><p>Evidence-supported period-end gaps: '+', '.join(f'{year}: {v:,.1f}' for year,v in current['gaps_m'].items())+'. Deficits carry forward.</p></section>'
    page+='<section><h2>Candidate A · five arithmetic checks</h2><table><tr><th>Check</th><th>Measured</th><th>Result</th></tr>'
    for label,value,passed in current['checks']:
        page+=f"<tr><td>{esc(label)}</td><td>{value:.1f}%</td><td>{'Pass' if passed else 'Fail'}</td></tr>"
    page+='</table><p>Direct WULF exposure: 0%. Underlying index exposure is unmeasured.</p></section><section><h2>Financing evidence and committee follow-up</h2>'
    sources=json.loads((ROOT/'evidence/financing.json').read_text(encoding='utf-8'))
    for item in report['review']:
        source=next(s for s in sources if s['id']==item['id'])
        page+=f"<p><a href='{esc(source['source'])}'>{esc(source['section'])}</a> · {esc(item['treatment'])} · {item['amount']:g} counted. {esc(item['reason'])}</p>"
    page+='</section><section><h2>Evidence requests before the next vote</h2>'
    requests=report['follow_up']
    if requests:
        page+='<ul>'+''.join('<li>'+esc(task)+'</li>' for task in requests)+'</ul>'
    else:
        page+='<p>No unresolved instrument flagged in this review. Recheck the source packet before reopening.</p>'
    return page+'</section></main></html>'


class Handler(BaseHTTPRequestHandler):
    def respond(self,route,pasted=None):
        try:
            content=render(decide(route,pasted))
            status=200
        except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
            content=render(problem=str(exc))
            status=422
        data=content.encode()
        self.send_response(status)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path!='/':
            return self.send_error(404)
        self.respond('saved')

    def do_POST(self):
        if self.path!='/':
            return self.send_error(404)
        size=int(self.headers.get('Content-Length',0))
        if not 0<=size<=65536:
            return self.send_error(413)
        fields=parse_qs(self.rfile.read(size).decode())
        self.respond(fields.get('route',['saved'])[0],fields.get('pasted',[''])[0])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8766)
    args=parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        print(f'Open http://127.0.0.1:{server.server_port}/',flush=True)
        server.serve_forever()
