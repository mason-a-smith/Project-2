I used OpenAI Codex to integrate the two models, interpret financing disclosures, draft the committee materials and test the system. The app includes a Purdue GenAI Studio API option and replays a documented Codex review by default.

The analysis and the decision are mine, Mason Smith. This is education, not investment advice.

# Foundation committee | TeraWulf funding review

Use this app to decide whether WULF can stay on routine valuation watch. It runs the same construction forecast twice, passes the funding result to the foundation portfolio monitor, and shows what evidence would reopen the position.

## Start the web app

Download the **capstone branch** from [GitHub](https://github.com/mason-a-smith/Project-2/tree/capstone) using Code → Download ZIP. Extract it. In a terminal in the extracted folder containing app.py, run:

```
python -B app.py
```

Open http://127.0.0.1:8766/ in your browser. Python 3.10 or newer suffices. All dependencies are included in the Python standard library. On Windows you can substitute `py -3` for `python`. For a busy port, run `python -B app.py --port 8767` and open the displayed address. Ctrl+C stops the server.

The opening screen replays the saved evidence review and evaluates **one fixed Candidate A portfolio** under two corporate funding cases. Read the verdict and peak gap, then examine each mandate check and the instrument-by-instrument credit interpretation. Open the manual protocol to see the exact prompt. A malformed or unsupported response withholds the decision. Select saved review again to recover. No key or network access is needed for replay.

For a new API review, obtain an API key and a currently available chat model from Purdue GenAI Studio. Set `PURDUE_GENAI_KEY` and `PURDUE_GENAI_MODEL` in the environment that launches Python. Select **Run Purdue API** and press **Evaluate decision**. Keep keys out of files. If access fails, paste the exact displayed prompt into your assistant, preserve its response, select **Validate pasted AI output**, paste the JSON and evaluate. Record tool, model, date and guard verdict for a new official run. [RCAC API guide](https://docs.rcac.purdue.edu/services/genai/api/)

Run the regression and HTTP checks with `python -B -m unittest discover -v`. The tests include a conflicting corporate signal and an unsupported revolver admission. [Decision memo](docs/decision-memo.md) · [Validation and locked record](docs/validation-and-ai-use.md) · [Manifest](MANIFEST.md).

The original Project 1 engine and Project 2 mandate checker are reused directly. The capstone adds an evidence review and monitoring decision. Its two-case comparison retains the June 30 capital structure, the October 19 evidence cutoff and Candidate A’s original holding definitions.
