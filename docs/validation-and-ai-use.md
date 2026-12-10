# Validation, AI use and Locked Changed-Input Record

**Question and ownership.** Mason supplied the [verbatim prediction](locked-prediction.md) and reports writing it with AI off. Codex transcribed it unchanged and executed the integrated run with AI assistance. This timing establishes ordering for the integrated comparison. The separate Project 1 zero-financing stress and its result had already been seen before this prediction, so this was a replication and integration test with prior knowledge of one component.

| Evidence | Record |
| --- | --- |
| Prediction published on GitHub | [Commit 4acb13f8](https://github.com/mason-a-smith/Project-2/commit/4acb13f862286e9edde6856d1f1ad80c4c65c839), 2026-12-10T02:16:55Z |
| First integrated run started | 2026-12-10T02:17:22.697039+00:00 |
| One change | Assumed incremental project-debt limit $3,500m → evidence-admitted $0m. |
| Fixed | Every other engine.BASE entry, six forecast periods, capex, rent, timing and Candidate A weights. |
| Baseline | No period gap, −$2,453.460229m residual equity, routine valuation watch. |
| Actual changed result | Gaps ($m) H2 2026 0, 2027 2,543.860, 2028 2,918.834, 2029 2,818.326, 2030 2,424.981 and 2031 1,950.495. DCF withheld. Funding review required. |
| Investment invariants | Both cases: 100% total weight, 0% lowest holding, 14% reserve eligible, 100% redeemable within five days and 0% largest nonexempt company. Five passes. Direct WULF 0%. |
| Reconciliation | The smaller limit failed to fund the plan. The defined falsifier did not occur. Both monitoring transition and allocation invariants matched Mason’s prediction. |

**Reuse.** engine.py comes from the repaired TeraWulf Project 1 engine. mandate.py comes from the Project 2 release and contains its original Lab 13 Candidate A. The runner retains original forecasts and computes new period funding diagnostics. The portfolio monitor consumes funding feasibility and the DCF availability signal. Test coverage pairs a five-check portfolio pass with a failed corporate plan, then injects a valuation into the failed case and checks that the system refuses release.

**AI log.** On December 9, 2026 local time, OpenAI Codex (GPT-6.2-astra) assisted in source review, integration, manual credit classification, tests and writing. Purdue’s API endpoint timed out in an external connectivity test and the session had no configured Purdue token. The live authenticated path is implemented and remains unverified. The executed review used the manual fallback with Codex. [RCAC protocol](https://docs.rcac.purdue.edu/services/genai/api/)

**Exact prompt and pasted output.** Both are saved verbatim in [manual-review.json](../evidence/manual-review.json), with model, date and route. The prompt asks the assistant to read contract status, beneficiary, time and use-of-proceeds context. Its output supplies each classification and the specific follow-up assigned to the committee. The app consumes those rows to calculate the revised facility limit. Missing, repeated or unknown instruments, unsupported positive amounts, out-of-packet citations and malformed output stop release. The citation guard matches the analyst’s source summaries. A human must check the underlying filing and review packet revisions.

**Challenge and disposition.** I challenged the saved AI output’s unresolved treatment of the revolver: could the $0.8m implied by subtracting outstanding letters from the old cap be admitted? Note 10 and the Kentucky collateral disclosure establish different observation dates. Neither establishes an October 19 cash draw available for the modeled project. I retained the AI’s unresolved classification and its request for borrower, permitted-use and draw-condition evidence. The automated challenge replaces its proposed treatment with “admit $0.8m” and confirms rejection. That altered response is a test injection. The saved response is the actual manual analysis.

**Decision limits.** Arithmetic verifies implementation and preserves prior results. Financing eligibility depends on the scope and timing of the public materials. A zero admitted amount leaves actual unobserved facilities unknown. Lease revenue, energy capacity and future collateral arrangements cannot be drawn as project cash. Historical reserve eligibility uses the original definitions, including the Treasury note. Later Project 2 risk controls and the old ETF pilot cannot authorize live use of Candidate A.
