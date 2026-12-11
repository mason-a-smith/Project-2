I used OpenAI Codex to integrate Project 1 funding and valuation with Project 2's allocation workflow, interpret financing disclosures and build this interactive dashboard. The financing review includes a Purdue GenAI Studio API option and replays a documented Codex review by default.

The analysis and the decision are mine, Mason Smith. This is education, not investment advice.

# Foundation committee | TeraWulf Allocation Studio

This Streamlit dashboard joins Project 1's construction funding and DCF with Project 2's dated fund return history. It compares the historical 65% SGOV / 35% ACWI reference, a user-selected direct WULF proposal funded from ACWI, and the lowest-risk SGOV/ACWI mix that passes the selected historical mandate rules.

## Start the app

From a clean checkout with Python 3.10 or newer:

```powershell
python -m pip install -r requirements.txt
python -B app.py
```

Open `http://127.0.0.1:8501/`. Keep the terminal open while using the dashboard; press Ctrl+C to stop it. You can also run `python -m streamlit run app.py` after installing the requirements.

## Use the controls

The sidebar has live sliders for WACC, terminal growth, proposed direct WULF weight, assumed WULF exposure embedded in ACWI, and a user-selected one-year WULF return scenario. Changing them reruns the DCF, the portfolio comparison, and the constrained ETF optimizer. The main screen shows the slider-selected trade, portfolio action gate, the separate system-use verdict, stacked allocation chart, a direct-WULF-weight chart that makes small target changes easier to see, a return curve and table for every 0.5% WULF allocation from 0% to 5%, live dollar metrics, WACC and terminal-growth valuation curves, and mandate checks. The ETF-only optimum is expected to remain unchanged by the direct WULF slider because the optimizer excludes WULF while its return/risk data are unavailable; the selected what-if portfolio and trade dollars do change.

Direct WULF exposure is funded by selling ACWI; SGOV remains at 65% in the trade proposal. The return table combines the user's WULF scenario with Project 2's annualized arithmetic average returns for SGOV and ACWI. It is a scenario calculator, not a prediction. A separate WULF -50% shock remains visible as one downside stress, not the assumed outcome for every case. The indirect WULF slider is a look-through assumption, not verified fund holdings. The portfolio calculation reports both direct and indirect WULF exposure and their downside impact. SGOV reserve eligibility remains provisional.

The optimizer uses Project 2's monthly SGOV and ACWI return observations and the 6.5% estimated-return, 3% reserve, 6.5% volatility and 8% WULF look-through limits. The 8% single-issuer cap is an inherited illustrative rule applied to direct WULF plus the slider's ACWI look-through assumption; it does not establish ACWI's actual WULF holdings. The optimizer selects the lowest-volatility eligible mix from the data-supported funds. WULF has no dated return series in Project 2, so its historical expected return, volatility and drawdown are marked **Not tested**; the optimizer does not invent those inputs or claim a globally optimal WULF weight. It displays an evidence-constrained fund optimum and a separate WULF what-if trade.

WACC and terminal growth update Project 1's DCF using the historical assumed $3.5 billion financing case, clearly labeled as a sensitivity rather than a verified commitment. The actual financing evidence remains a separate gate: the reviewed packet admits $0 of incremental construction financing and withholds that case's DCF. The historical changed-input record is preserved.

Project 1's repaired forecast and DCF are reused in `engine.py`. Project 2's dated monthly price file is in `evidence/project2-prices.csv`, with source metadata in `evidence/project2-prices-source.json`. The allocation controls are implemented in `dashboard_model.py` and `committee.py`.

## Financing AI review

The app replays the saved evidence review by default. The sidebar can call Purdue GenAI Studio or validate pasted JSON against the same evidence and schema guard. For API access, set `PURDUE_GENAI_KEY` and `PURDUE_GENAI_MODEL` in the launch environment. Keep credentials out of project files. [Purdue GenAI Studio API guide](https://docs.rcac.purdue.edu/services/genai/api/)

The synthetic funded scenario remains a test fixture only. It is not financing evidence or the live committee case.

Run the checks with `python -B -m unittest discover -v` after installing the requirements. They cover the locked funding change, both trade gates, and live slider-driven calculations.

[Decision memo](docs/decision-memo.md) · [Validation and AI use](docs/validation-and-ai-use.md) · [Manifest](MANIFEST.md)
