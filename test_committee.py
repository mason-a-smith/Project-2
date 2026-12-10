"""Integration, evidence-admission and live HTTP checks. Run python -m unittest -v."""
import json
import threading
import unittest
from urllib.request import urlopen
from http.server import ThreadingHTTPServer
from app import Handler
from ai_review import ROOT, review_financing, validate_review
from committee import decide, monitor
import mandate


class CommitteeTests(unittest.TestCase):
    def test_contradiction(self):
        result=decide()
        base, changed=result['cases'].values()
        self.assertEqual(base['weights_pct'],changed['weights_pct'])
        self.assertEqual(base['checks'],changed['checks'])
        self.assertTrue(all(c[2] for c in changed['checks']))
        self.assertAlmostEqual(base['valuation']['equity_value'],-2453.460229,places=5)
        self.assertAlmostEqual(max(changed['gaps_m'].values()),2918.834024,places=5)
        self.assertIsNone(changed['valuation'])
        self.assertEqual(base['status'],'Routine valuation watch')
        self.assertEqual(changed['status'],'Funding review required')
        self.assertEqual(changed['direct_wulf_pct'],0)
        with self.assertRaises(ValueError):
            monitor(dict(changed,valuation=base['valuation']),mandate.CANDIDATES['A'])

    def test_challenge_revolver(self):
        packet=json.loads((ROOT/'evidence/financing.json').read_text(encoding='utf-8'))
        rows=review_financing()
        revolver=next(r for r in rows if r['id']=='RC')
        revolver.update(treatment='admit',amount=0.8)
        with self.assertRaisesRegex(ValueError,'drawability'):
            validate_review(packet,json.dumps(rows))
        with self.assertRaises(ValueError):
            validate_review(packet,json.dumps(rows[:-1]))

    def test_browser_entry(self):
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                with urlopen(f'http://127.0.0.1:{server.server_port}/',timeout=5) as response:
                    self.assertIn('Funding review required',response.read().decode())
            finally:
                server.shutdown()
                thread.join()
