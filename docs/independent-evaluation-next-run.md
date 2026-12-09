# Independent evaluation handoff, 9 December 2026

Status: awaiting an independently authored private practitioner case set. No new evaluation result is claimed. The 30 November repeated developer-written regression runs remain the current model evidence. Production use stays on hold.

Use the [independent protocol](independent-evaluation-protocol.md) for authorship, isolation, labels, privacy and acceptance criteria. Its older historical sections describe earlier evidence; read the dated current [results](evaluation-results.md) first.

Before authoring, freeze the engine code SHA, screen prompt hash, provider/model/settings, scoring rubric, risk-class coverage and acceptance thresholds. Appoint a qualified practitioner author and separate label adjudicator. Keep fictional case text, expected labels and authorship manifest outside Git; do not use developer-written or model-generated cases as independent evidence.

Run the existing private preflight on the approved file. After privacy and provider-spending approval, run the frozen harness with the private set and preserve the public-safe aggregate report. Capture harmful misses by risk class, over-escalations, specialist-routing errors and disagreement rates. Record per-request latency, provider usage/cost and reviewer minutes in a separate private run log; the current replay reports do not measure those operational quantities.

An acceptable handoff includes dataset hash and provenance, code/prompt/model versions, run date, predeclared thresholds, aggregate outcomes, failure adjudication and a signed human release decision. A preflight pass alone cannot certify independence. Do not tune on the set and continue calling it unseen.
