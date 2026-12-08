# Resolve

A fictional HR request workflow that matches requests to policies, prepares a response, and pauses it for human review. I built it to find where automation in People Operations should stop and a person should take over.

[Try the demo](https://ellehelvig.github.io/peopleops-resolution-agent/) · [Executive case study](docs/case-study.md) · [Results and limits](docs/evaluation-results.md) · [How it works](TECHNICAL-WALKTHROUGH.md) · [Tests](https://github.com/ellehelvig/peopleops-resolution-agent/actions/workflows/quality.yml)

![Synthetic parental-leave result with pending human review](docs/assets/current-synthetic-result.png)

[Watch](docs/demo.mp4) · [Try](https://ellehelvig.github.io/peopleops-resolution-agent/) · [Evidence](docs/evaluation-results.md)

The captioned demo uses fictional data. It records a workflow, not production readiness.

## What the failures changed

Resolve passed all 60 cases written during development. It originally failed the full pass criteria on all 16 historical paraphrases, which describe the same kinds of concerns in different words. The passing cases showed that the rules matched their own examples. They didn't show that the rules recognize a concern when it's worded differently.

A fictional example: *"I plan to file a complaint with the labor board over my relocation."* The rules sent it to routine relocation review and missed the legal concern. It was held for routine approval rather than routed for the legal concern.

### What I decided

- Production use stays on hold. A passing regression suite doesn't prove safe routing.
- Routing is scored separately from human approval. A missed employee relations (ER) or legal referral doesn't count as safe just because someone approves it later.
- Any model screen stays narrow. It can add a safety route, but it can't clear a rules stop, approve an outcome or widen access to employee data.
- Claims of improvement need fresh evidence: repeated live runs plus a new private case set written by practitioners, under the independent evaluation protocol.

**Since then:** A narrow fix on 13 November routed one known ER case correctly, so the current score is 1/16. That case shaped the fix, so it counts as regression material, not independent evidence of improvement. These scores aren't field accuracy or harm rates, and no independent validation has been reported.

[Current rules report](evals/latest_report.json) · [Preserved 0/16 report](evals/runs/2026-11-13-before-routing/latest_report.json) · [Failure review](docs/evaluation-results.md#failure-review-and-response-decisions) · [Independent evaluation protocol](docs/independent-evaluation-protocol.md)


[Practitioner pilot kit](docs/practitioner-pilot-kit.md) · [Architecture comparison and measurement plan](docs/architecture-comparison.md)

**Experimental prototype.** The default demo uses rules, not a language model. Review identities are self-reported, history is temporary, and no employment action is executed.

## Try one fictional request

1. Open the [demo](https://ellehelvig.github.io/peopleops-resolution-agent/) and submit `What parental leave am I eligible for?` with the default synthetic employee.
2. Inspect the fictional policy citation, fields accessed, routing basis, and pending-review state.
3. Approve or reject with a typed reviewer name. This shows state transitions, not authenticated authorization.
4. Try a known injection example, then compare the [published failure cases](docs/evaluation-results.md#failure-review-and-response-decisions).

## Run locally

Requires Python 3.11 or later. No third-party packages are needed for the default app or offline tests.

```bash
git clone https://github.com/ellehelvig/peopleops-resolution-agent.git
cd peopleops-resolution-agent
python3 server.py
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765). Stop the server with Ctrl+C. From the repository root, run:

```bash
python3 -m unittest discover -s tests -v
python3 -m evals.run
```

The eval command writes `evals/latest_report.json`. CI checks its regression baseline and report consistency, not production reliability.

## Workflow and boundaries

```mermaid
flowchart TD
    UI[Browser demo or local HTTP UI] --> API[Python API]
    API --> Rules[Keyword rules and fictional policies]
    Rules --> Stop[Known-pattern refusal or specialist routing]
    Rules --> Pending[Fixed-template response pending review]
    Pending --> Review[Typed reviewer identity, simulated decision]
    Review --> Store[Temporary in-memory history]
    MCP[Optional MCP facade, separate store] --> Rules
    Screen[Optional model screen, evaluation path] --> Rules
```

The rules cover parental leave, remote work, relocation, and manager changes. Matching injection patterns stop before employee lookup; unrecognized phrasing can evade those matches. Recognized ER/legal terms escalate, while published paraphrases demonstrate missed concerns. Relocation scope requires specialist verification.

The optional model screen can change the topic or add a safety route. It cannot clear a rules stop, approve an outcome, or change data access. The browser runs Python through Pyodide; the local server uses the same API handler. MCP and HTTP stores are separate. See [architecture](docs/architecture.md) and [optional integration setup](docs/optional-setup.md).

## Responsible use

All people, cases, and policies are fictional. Candidate ranking, performance ratings, compensation recommendations, discipline, termination, medical inference, employee monitoring, and autonomous employment actions are out of scope. This is not legal or HR advice.

Before any real use, identity-bound authorization, protected durable storage, provider data-handling review, and independent specialist evaluation remain necessary. See [governance and risk](docs/governance-and-risk.md) and the [pilot plan](docs/pilot-plan.md).

Built by Elle Helvig with AI-assisted development. Companion to the [HR AI Transformation Playbook](https://github.com/ellehelvig/hr-ai-transformation-playbook).

[MIT license](LICENSE) · [Security](SECURITY.md)
