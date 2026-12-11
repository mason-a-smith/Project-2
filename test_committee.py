"""Integration and HTTP checks for the Project 1 / Project 2 committee flow."""
import json
import unittest
from ai_review import ROOT, review_financing, validate_review
from committee import decide, evaluate_trade, funding_case
from dashboard_model import run_sensitivity


class CommitteeTests(unittest.TestCase):
    def test_unfunded_proposals_keep_portfolio_impact_visible(self):
        result = decide()
        options = result['portfolio_comparison']['options']
        self.assertEqual(len(result['portfolio_comparison']['reference_metrics']['mandate_checks']), 5)
        financing = result['portfolio_comparison']['financing_scenarios']
        self.assertEqual(financing['Assumed $3.5bn']['1.0% WULF']['first_block']['gate'], 'Valuation')
        self.assertEqual(financing['Evidence-supported']['1.0% WULF']['first_block']['gate'], 'Funding')
        self.assertEqual(financing['Assumed $3.5bn']['1.0% WULF']['impact']['proposed_weights'],
                         financing['Evidence-supported']['1.0% WULF']['impact']['proposed_weights'])
        for label, pct, loss in [('0.5% WULF', .005, -250_000), ('1.0% WULF', .01, -500_000)]:
            option = options[label]
            self.assertEqual(option['first_block']['gate'], 'Funding')
            self.assertFalse(option['trade_allowed'])
            self.assertEqual(option['impact']['trade']['sell'], 'ACWI')
            self.assertEqual(option['impact']['trade']['buy'], 'WULF')
            self.assertEqual(option['impact']['downside_scenario']['incremental_loss_dollars'], loss)
            self.assertEqual(option['impact']['proposed_weights']['SGOV'], .65)
            self.assertEqual(option['impact']['historical_metrics']['proposed_volatility'], 'Not tested')
        one = options['1.0% WULF']['impact']
        self.assertEqual(one['trade']['sell_dollars'], 1_000_000)
        self.assertEqual(one['trade']['buy_dollars'], 1_000_000)
        self.assertEqual(one['reserve_eligible_dollars_provisional'], 65_000_000)
        self.assertEqual(result['portfolio_action']['first_block']['gate'], 'Funding')
        self.assertEqual(result['system_use_verdict']['verdict'], 'REVISE')

    def test_funded_synthetic_fixture_reaches_valuation_gate(self):
        evidence_case = funding_case(0)
        self.assertFalse(evidence_case['funded'])
        option = evaluate_trade(evidence_case, .01, fixture_funded=True)
        self.assertTrue(option['fixture_funded'])
        self.assertEqual(option['first_block']['gate'], 'Valuation')
        self.assertIsNotNone(option['valuation'])
        self.assertLess(option['valuation']['equity_value'], 0)
        self.assertEqual(option['impact']['downside_scenario']['incremental_loss_dollars'], -500_000)

    def test_project1_baseline_and_locked_change_reproduced(self):
        base = funding_case(3500)
        changed = funding_case(0)
        self.assertTrue(base['funded'])
        self.assertAlmostEqual(base['valuation']['equity_value'], -2453.460229, places=5)
        self.assertFalse(changed['funded'])
        self.assertIsNone(changed['valuation'])
        self.assertAlmostEqual(max(changed['gaps_m'].values()), 2918.834024, places=5)

    def test_financing_review_rejects_unsupported_revolver(self):
        packet = json.loads((ROOT / 'evidence/financing.json').read_text(encoding='utf-8'))
        rows = review_financing()
        revolver = next(r for r in rows if r['id'] == 'RC')
        revolver.update(treatment='admit', amount=.8)
        with self.assertRaisesRegex(ValueError, 'drawability'):
            validate_review(packet, json.dumps(rows))
        with self.assertRaises(ValueError):
            validate_review(packet, json.dumps(rows[:-1]))

    def test_live_slider_inputs_update_valuation_and_allocation(self):
        base = run_sensitivity(.10, .02, .01, 0, evidence_limit=0)
        changed = run_sensitivity(.12, .01, .03, .10, evidence_limit=0)
        self.assertNotEqual(base['valuation']['assumed_funded_equity_value_m'],
                            changed['valuation']['assumed_funded_equity_value_m'])
        self.assertEqual(base['allocation']['trade_dollars'], 1_000_000)
        self.assertEqual(changed['allocation']['trade_dollars'], 3_000_000)
        self.assertAlmostEqual(changed['allocation']['proposal']['ACWI'], .32)
        self.assertGreater(changed['allocation']['total_wulf_exposure_pct_nav'],
                           base['allocation']['total_wulf_exposure_pct_nav'])
        self.assertEqual(base['first_block']['gate'], 'Funding')
        self.assertEqual(changed['allocation']['proposal_historical_volatility'], 'Not tested')
        self.assertEqual(len(base['allocation']['return_by_weight']), 11)
        self.assertEqual(len(base['allocation']['return_scenarios_by_weight']), 11)
        loss_case = run_sensitivity(.10, .02, .01, 0, evidence_limit=0, wulf_return_pct=-.50)
        gain_case = run_sensitivity(.10, .02, .01, 0, evidence_limit=0, wulf_return_pct=.50)
        self.assertAlmostEqual(gain_case['allocation']['selected_portfolio_12m_return_scenario']
                               - loss_case['allocation']['selected_portfolio_12m_return_scenario'], .01)
        self.assertEqual(len(base['valuation']['wacc_curve']), 7)
        self.assertEqual(len(base['valuation']['growth_curve']), 5)


if __name__ == '__main__':
    unittest.main()
