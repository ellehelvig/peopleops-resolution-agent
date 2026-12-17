# Validation and limits

Dated review: 17 December 2026. These are executed software checks on fictional data, not recruiter feedback or evidence of organizational effectiveness.

Baseline commit: `a685372aec9b4a96cc50081a21981b722bc32dc3`. The after column records execution from a fresh local clone of the review branch. GitHub PR checks are separate.

| Check | Command or method | Before | After |
|---|---|---|---|
| Default setup | `Python 3.12, no third-party packages for the default app` | Pass | Pass |
| Offline tests | `python3 -m unittest discover -s tests -v` | 97 passed with loopback sockets allowed | 97 passed with loopback sockets allowed |
| Deterministic evaluation | `python3 -m evals.run` | 60/60 familiar regression cases; 1/16 known paraphrases | Unchanged: 60/60 familiar cases; 1/16 known paraphrases |
| Optional locked setup | `Install requirements-bootstrap.txt and requirements-optional-lock.txt; python -m pip check` | Pass | Pass; pip check passed |
| MCP startup | `python mcp_server.py; initialize and list tools over stdio` | 3 tools returned | 3 tools returned |
| Recorded model report | `Replay compare(load_recorded()) and compare committed set outputs` | Recordings only, not a fresh live model run | All four recorded set outputs match the committed report; no live model call |
| Optional dependency advisories | `pip-audit against installed optional environment` | 0 reported vulnerabilities | 0 reported vulnerabilities |

## Reproduce and interpret

Use the supported Python version and commands in the README. Python checks used 3.12 on macOS ARM64. Browser checks used Node 22.23.4 and the locked Playwright browser. The first restricted Resolve test run could not bind its localhost server; the permitted loopback rerun passed. This is an environment limitation, not a repaired routing defect.

A passing test proves only its asserted behavior and cases. It does not prove fair summarization, independent routing coverage, authenticated approval, legal compliance, employee adoption or business outcomes.

## Not run

- A new paid live-model evaluation or provider cost/latency measurement.
- An unseen practitioner-authored evaluation or real employee pilot.
- Windows execution in this local audit, production access/privacy certification, or an exhaustive assistive-technology audit.

Known routing failures and independent-evaluation holds remain visible. Check the PR’s exact-head CI before merging.

## Browser verification

The published baseline overflowed by 5px at a 390px viewport. The reviewed local demo fit at 375px, 390px and desktop width; all tabs remained reachable. A fictional parental-leave request still returned a policy citation and `waiting_approval`. Only tab wrapping changed; routing failures remain.
