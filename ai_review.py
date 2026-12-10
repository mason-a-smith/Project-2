"""Interpret cutoff evidence, then check it against the analyst's admission controls."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
ENDPOINT = 'https://genai.rcac.purdue.edu/api/chat/completions'


def review_financing(route='saved', pasted=None):
    packet = json.loads((ROOT/'evidence/financing.json').read_text(encoding='utf-8'))
    replay = json.loads((ROOT/'evidence/manual-review.json').read_text(encoding='utf-8'))
    prompt = replay['prompt']
    if json.loads(prompt.split('\n\n', 1)[1]) != packet:
        raise ValueError('Evidence changed. Prepare a fresh prompt and review.')
    if route == 'purdue':
        token = os.environ.get('PURDUE_GENAI_KEY')
        model = os.environ.get('PURDUE_GENAI_MODEL')
        if not token or not model:
            raise ValueError('Set PURDUE_GENAI_KEY and PURDUE_GENAI_MODEL locally.')
        body = {'model': model, 'messages': [{'role':'user', 'content':prompt}], 'temperature':0}
        request = Request(ENDPOINT, data=json.dumps(body).encode(), headers={
            'Content-Type':'application/json', 'Authorization':'Bearer '+token})
        with urlopen(request, timeout=30) as response:
            raw = json.load(response)['choices'][0]['message']['content']
    elif route == 'paste':
        raw = pasted
    elif route == 'saved':
        raw = replay['output']
    else:
        raise ValueError('Unknown AI review route')
    return validate_review(packet, raw)


def validate_review(packet, raw):
    rows = json.loads(raw)
    if not isinstance(rows,list) or len(rows)!=len(packet):
        raise ValueError('Incomplete financing review')
    by_id = {item['id']:item for item in packet}
    seen = set()
    for row in rows:
        if not isinstance(row,dict) or set(row)!={'id','treatment','amount','reason','evidence'}:
            raise ValueError('Unexpected review schema')
        key = row['id']
        if key not in by_id or key in seen:
            raise ValueError('Unrecognized or repeated instrument')
        seen.add(key)
        source = by_id[key]
        if source['date']>'2026-10-19' or not isinstance(row['evidence'], str) or len(row['evidence'])<8 or row['evidence'] not in source['text']:
            raise ValueError('Cutoff or source citation failed')
        if not isinstance(row['reason'],str) or not 12<=len(row['reason'])<=700:
            raise ValueError('Missing instrument interpretation')
        if type(row['amount']) not in (int,float) or not 0<=row['amount']<=source['ceiling']:
            raise ValueError('Invalid or excessive amount')
        # A future reviewed packet may contain a dated, analyst-reconciled draw amount.
        if row['treatment']=='admit':
            certificate=source.get('draw_certificate', {})
            if (not certificate or certificate.get('as_of')!='2026-10-19'
                    or certificate.get('project') not in ('Justified','Lake Mariner')
                    or certificate.get('incremental_undrawn_m')!=row['amount']
                    or row['amount']<=0 or not certificate.get('source_url')):
                raise ValueError('Positive admission requires dated evidence of incremental construction drawability')
        elif row['treatment'] not in ('exclude','unresolved') or row['amount']!=0:
            raise ValueError('Invalid treatment or inconsistent excluded amount')
    return rows
