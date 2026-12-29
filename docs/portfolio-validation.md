# What was tested

Last run: 28 December 2026. All data is fictional.

| Check | Command | Result |
|---|---|---|
| Offline tests | `python3 -m unittest discover -s tests -v` | 105 pass |
| Rules evaluation | `python3 -m evals.run` | 60/60 familiar cases, 1/16 paraphrases |
| Recorded model runs | `python3 -m evals.compare` | Replay matches the 30 November report. No new model run |

## What this does not prove

- That the routing works on cases written by practitioners. None have been supplied.
- That reviewer names are real. They are typed, not verified.
- That it is ready for employee data. Access, privacy and storage work remains.
