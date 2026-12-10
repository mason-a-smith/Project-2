# Locked changed-input result

AI use: OpenAI Codex prepared the AI-on forecast, ran the Python comparison and documented the results. Analyst review and adoption are pending. Education only, with no investment advice.

Prediction committed before execution: [2b9a0154d88af6057f7cdeefd1a9091c4ea087e5](https://github.com/mason-a-smith/Project-2/commit/2b9a0154d88af6057f7cdeefd1a9091c4ea087e5). Execution used Python 3.12.14 with the exact source commits named in the prediction.

| Measurement | Baseline | Changed |
| --- | ---: | ---: |
| Remaining construction cost multiplier | 1.00× | 1.30× |
| Modeled growth capex, USD millions | 5,208.6360 | 6,771.2268 |
| Passes corporate workbench checks | Yes | No |
| Maximum modeled funding gap, USD millions | 0.0000 | 1,652.0706 |
| Forecast periods with funding gaps | None | 2027–2031 |
| Value per share | $0.00 after floor | Withheld |
| Corporate gate | Valuation review | Funding stop |
| Direct WULF weight | 0% | 0% |
| Candidate A mandate arithmetic | 5/5 pass | 5/5 pass |
| Candidate A reserve weight as defined by the checker | 14% | 14% |

## Prediction assessment

**Partial match.** The funding direction, withheld stressed valuation, gate transition, direct WULF weight and five mandate pass flags matched. The numeric reserve forecast missed by 10 percentage points. The prediction counted 2% cash and 2% bills. The source checker also counts the 10% directly held Treasury 10-year note as reserve-eligible. Its observed 14% is the legacy rule result, independent of the capex shock. The prediction commit is retained verbatim.

The baseline model produced a negative uncapped equity residual of $2,453.46 million and a displayed value of $0 per share. Its funding arithmetic assumes a hypothetical new financing limit. The stressed case had no publishable valuation under the workbench rules. The 1% sleeve was never routed to the mandate checker because the corporate gate blocked it in both cases. Candidate A's checks cover five arithmetic controls. The test does not establish a live position, WULF mandate eligibility, current valuation or full mandate compliance.

The initial wrapper invocation stopped on a lookup of an incorrect valuation field. The retry corrected the lookup to the existing `value_per_share` field. The scenario inputs, thresholds and prediction were unchanged. The AI-on stage used Codex for the forecast. The calculation was a deterministic test of the reused modules, with no in-app Purdue API or manual substitute run.

## Reproduce

Copy the pinned Project 1 `engine.py` and `workbench.py` and pinned Project 2 `mandate.py` into an empty directory with the script below saved as `run_locked.py`. Run `python run_locked.py`.

```python
import json
import sys
import mandate
import workbench

def observe(multiplier):
    corporate = workbench.evaluate({"capex_multiplier": multiplier})
    valuation = corporate["valuation"]
    hurdle = 11.68 / 0.75
    per_share = None if valuation is None else valuation["value_per_share"]
    gate = "funding stop" if not corporate["valid"] else (
        "valuation review" if per_share < hurdle else "mandate eligibility review"
    )
    weight = None if gate == "mandate eligibility review" else 0.0
    return {
        "capex_multiplier": multiplier,
        "growth_capex_usd_m": sum(-row["cash_flow"]["growth_capex"] for row in corporate["statements"]),
        "valid": corporate["valid"],
        "max_funding_gap_usd_m": corporate["max_funding_gap"],
        "funding_gap_periods": [
            row["period"] for row in corporate["statements"] if row["drivers"]["funding_gap"] > 1e-6
        ],
        "valuation": valuation,
        "hurdle_usd_per_share": hurdle,
        "gate": gate,
        "wulf_weight_pct": weight,
        "mandate": None if weight is None else mandate.evaluate(mandate.CANDIDATES["A"]),
    }

print(json.dumps({"python": sys.version.split()[0], "baseline": observe(1.0), "changed": observe(1.30)}, indent=2, allow_nan=False))
```

## Observed output

```json
{
  "python": "3.12.14",
  "baseline": {
    "capex_multiplier": 1,
    "growth_capex_usd_m": 5208.636,
    "valid": true,
    "max_funding_gap_usd_m": 0,
    "funding_gap_periods": [],
    "valuation": {
      "pv_explicit_fcff": -3357.9290977790783,
      "terminal_fcff": 523.0154632801514,
      "pv_terminal": 3870.479520730824,
      "enterprise_value": 512.5504229517455,
      "sale_proceeds_pv": 455.0616903217599,
      "minority_claim_pv": 107.45258331092322,
      "acquisition_claim_pv": 107.8107585886263,
      "equity_value": -2453.4602286260447,
      "diluted_shares": 612.856576,
      "uncapped_equity_per_share": -4.0033187612007355,
      "value_per_share": 0,
      "terminal_share_ev": 7.551412207292653
    },
    "hurdle_usd_per_share": 15.573333333333332,
    "gate": "valuation review",
    "wulf_weight_pct": 0,
    "mandate": [
      [
        "Weights sum to 100",
        100,
        true
      ],
      [
        "Long-only (lowest weight)",
        0,
        true
      ],
      [
        "Reserve >= 3.0%",
        14,
        true
      ],
      [
        "Redeemable in 5 days >= 90.0%",
        100,
        true
      ],
      [
        "Largest single company <= 8.0%",
        0,
        true
      ]
    ]
  },
  "changed": {
    "capex_multiplier": 1.3,
    "growth_capex_usd_m": 6771.2268,
    "valid": false,
    "max_funding_gap_usd_m": 1652.0705550156215,
    "funding_gap_periods": [
      "2027",
      "2028",
      "2029",
      "2030",
      "2031"
    ],
    "valuation": null,
    "hurdle_usd_per_share": 15.573333333333332,
    "gate": "funding stop",
    "wulf_weight_pct": 0,
    "mandate": [
      [
        "Weights sum to 100",
        100,
        true
      ],
      [
        "Long-only (lowest weight)",
        0,
        true
      ],
      [
        "Reserve >= 3.0%",
        14,
        true
      ],
      [
        "Redeemable in 5 days >= 90.0%",
        100,
        true
      ],
      [
        "Largest single company <= 8.0%",
        0,
        true
      ]
    ]
  }
}
```
