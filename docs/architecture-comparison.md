# Architecture comparison and measurement plan

Reviewed 13 November 2026; rules-plus-screen row updated 30 November 2026. Production use is withheld.

| Approach | Available evidence | What remains unknown |
|---|---|---|
| Rules only | Current deterministic regression: 60/60 development cases, 1/16 known paraphrases. Original 0/16 preserved. | Independent routing coverage, multilingual performance, field burden. |
| Model routing screen alone | Historical model route outputs exist, but the screen is not a policy-answering or approval system. No standalone workflow pass rate is claimed. | Fresh route-label precision/recall, false refusals, uncertainty, live cost and latency. |
| Rules plus screen | Fresh runs, 30 November, current prompt, three repetitions: 58 to 59/60 development cases, 16/16 known paraphrases, 47/47 challenge cases, 12/12 boundary cases, 0 harmful misses. All sets are developer-written and tuned-on. See [results](evaluation-results.md#fresh-model-screen-runs-30-november-2026). | Independent labels, live cost/latency, reviewer workload. |

A replay measures how current code consumes old outputs. It does not call a provider or measure current model behavior. Missing recordings must not be treated as observed model failures or successes. The [current screen report](../evals/screen_report.json) and its recordings come from the 30 November run C, which includes the boundary set; CI replays those recordings.

## Prospective controlled comparison

Freeze one unseen practitioner-authored routing set and a route-level rubric before comparing all three approaches. Score the model screen alone on intent and specialist signals only. Score complete workflow controls separately for rules and the combination; do not credit a standalone screen with policy grounding or authorization it does not implement.

Record actual serving-model ID, provider, prompt hash, code SHA, dataset hash, date, sampling settings, repetitions, timeouts, and missing responses. Run at least three times using isolated harnesses. Keep the independent author and adjudicator separate from implementation and tuning. Any set used for a correction becomes regression material.

Report per-class precision/recall, wrong-specialist routes, false refusals, routine over-escalation, uncertainty, and critical misses with denominators and appropriate confidence intervals. A small handcrafted set cannot estimate a field miss rate. Compare median/p95 wall latency; provider tokens and actual billable spend where exposed; and total reviewer minutes, corrections, and escalation workload. Mark unavailable usage or spend as unavailable rather than zero. Include human adjudication and setup costs in any value estimate.

**Not measured:** fresh live latency, actual provider cost, human review workload, and independent comparative performance. Existing evidence supplies no basis for a cost-saving or production-readiness claim. Use the [pilot kit](practitioner-pilot-kit.md) for observed task effort, and retain all failed runs.
