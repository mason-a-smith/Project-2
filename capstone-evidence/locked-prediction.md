# Locked changed input — TeraWulf construction cost

AI use: OpenAI Codex drafted this prediction and will execute and document the comparison. Analyst review and adoption are pending. Education only, with no investment advice.

## Fixed before execution

- Corporate source: `mason-a-smith/Project-1---TeraWulf@306c07bf0b26a951c4b172e3883be44cec9e6895`, `engine.py` and `workbench.py`.
- Investment source: `mason-a-smith/Project-2@62acc6122f414198ea8554bf9f2afe494c0f5d08`, `mandate.py`, Candidate A (2% cash, 2% Treasury bills, 10% Treasury 10-year note, 60% global equities and 26% investment-grade bonds).
- Single change: `capex_multiplier` from 1.00 to 1.30 (+30% of modeled remaining construction cost). Keep all other workbench controls, including the hypothetical $3,500m financing limit, and all mandate inputs fixed. USD amounts from the corporate model are in millions. Use the existing historical case and omit live data.
- Test a hypothetical 1% WULF sleeve funded from global equity (60% to 59%) only if the corporate gate passes. The gate requires a valid funded forecast and modeled value per share at least $11.68 / 0.75, using Project 1's dated price hurdle and 25% margin-of-safety rule. The gate is illustrative. It does not authorize an investment. If the corporate gate fails, WULF stays at 0% and the unchanged Candidate A is sent to the original mandate checker. If the gate passes, the demonstration stops for WULF mandate eligibility review because Candidate A's checker has no WULF metadata.

## AI-on prediction

I expect the baseline corporate forecast to pass its modeled funding checks but fail the margin-of-safety gate. I expect the higher capex to produce a positive funding gap, an invalid forecast and a withheld valuation. The corporate gate should switch from valuation review to funding stop. WULF should remain at 0% in both cases. Candidate A should continue to pass all five arithmetic mandate checks and retain 4% reserves. A funding stop that leaves the weight unchanged still changes the reason the portfolio cannot add WULF.

The prediction misses if any expected gate state, valuation availability, funding-gap direction, WULF weight or mandate result differs. Record both observations and any surprise in a separate GitHub commit following this one. This record uses Codex for the AI-on prediction. The scenario computation uses Python and the two existing modules. No Purdue API output is assumed or represented here.
