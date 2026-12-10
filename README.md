I used OpenAI Codex to integrate Project 1 funding and valuation with Project 2's allocation workflow, interpret financing disclosures and test the system. The app includes a Purdue GenAI Studio API option and replays a documented Codex review by default.

The analysis and the decision are mine, Mason Smith. This is education, not investment advice.

# Foundation committee | TeraWulf allocation review

The app compares Project 2's historical 65% SGOV / 35% ACWI simulation with proposals to sell ACWI and buy 0.5% or 1% WULF in a $100 million simulated fund. Project 1 funding feasibility and valuation determine the first condition blocking each trade. The allocation impact remains visible even when a gate blocks execution.

## Start the web app

Download the **capstone** branch from [GitHub](https://github.com/mason-a-smith/Project-2/tree/capstone), extract it and run this command from the folder containing `app.py`:

```powershell
python -B app.py
```

Open `http://127.0.0.1:8766/`. Python 3.10 or newer is sufficient. The app uses the standard library. To use another port, run `python -B app.py --port 8767` and open the printed address. Press Ctrl+C to stop the server.

## Read the decision

The first screen says what the proposed trade is, its portfolio consequences and the first blocking condition. At 1%, it sells $1 million of ACWI and buys $1 million of WULF while leaving the $65 million SGOV sleeve unchanged. If WULF falls 50% while ACWI is flat, that trade adds $500,000 of loss versus the reference portfolio. SGOV reserve eligibility is provisional. The proposed WULF portfolio's historical volatility and drawdown are marked **Not tested** because WULF is absent from Project 2's dated return data.

The financing and valuation drill-down compares the historical $3.5 billion assumed limit with the $0 amount admitted by the cutoff evidence. The assumed case blocks at valuation; the evidence-supported case blocks at funding. The app also reports the system-use verdict separately from the allocation action. The synthetic funded case used in tests is a test fixture, not a financing claim or live scenario.

Project 1's repaired corporate forecast and DCF are reused in `engine.py`. Project 2's allocation workflow and dated four-fund price history are reused from the repaired portfolio work; the 65/35 simulation and portfolio comparisons are implemented in `committee.py`. Project 2 historical data provenance and download timing are in `evidence/project2-prices-source.json`. The cutoff financing interpretation is guarded in `ai_review.py`.

## AI financing review

By default the app replays the documented AI review. For a live API call, set `PURDUE_GENAI_KEY` and `PURDUE_GENAI_MODEL` in the launching environment, choose **Run Purdue API** and submit. Keep keys out of files. If API access is unavailable, paste the exact prompt in the manual protocol, preserve the complete JSON response, choose **Validate pasted AI output** and submit. Invalid, unsupported or incomplete output withholds the decision. [Purdue GenAI Studio API guide](https://docs.rcac.purdue.edu/services/genai/api/)

## Verify

Run `python -B -m unittest discover -v`. The end-to-end checks cover the funding and valuation gates, the synthetic funded test fixture, the two proposed trades, portfolio impact, the historical locked input and the browser entry point.

[Decision memo](docs/decision-memo.md) · [Validation and AI use](docs/validation-and-ai-use.md) · [Manifest](MANIFEST.md)
