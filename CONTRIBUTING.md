# Contributing

Resolve is a synthetic HR workflow demo. It is not a production system or a source of HR or legal advice.

- **Keep people in charge.** Consequential outcomes need human approval. The demo must not carry out employment actions.
- **Keep data access small.** Stop sensitive requests before any employee lookup.
- **Fail toward a person.** If a check is unsure or breaks, the request goes to human review. A model screen can add a stop. It cannot clear one, approve an outcome or widen data access.
- **Do not overstate keywords.** A keyword match is not proof of intent or permission.
- **Test every behavior change.** Add a focused case for the expected result and one for the safety boundary.
- **Keep the evidence.** If an evaluation result changes, find out why before updating the report.
- **Use fictional data only.** No personal data or credentials in code, tests, reports or examples.

Before opening a pull request:

```bash
python3 -B -m unittest discover -s tests
git diff --check
```
