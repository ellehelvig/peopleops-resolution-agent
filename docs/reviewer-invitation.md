# Outside review: how to take part

Status, 28 December 2026: open for reviewers. No outside result exists yet.

Resolve's test cases were all written by the person who built it. The next step is cases written by people who handle these requests for a living. This page explains who is needed and what to do.

## Who is needed

Two or three people, none of whom helped build Resolve or have read its published cases:

- **A case author** from Employee Relations or HR operations.
- **A second reader** who checks the author's routing without seeing the first answers.
- **An employment lawyer or compliance partner** for the cases marked Legal.

## The ask

Write 12 made-up employee messages and note who should handle each one first. It takes about an hour. Everything must be invented: no real people, employers or cases. Totals are published whether they are good or bad. Reviewers are named only if they want to be.

## Guide for the reviewer

Please do not read the project's test cases or results first. A fresh view is the point.

1. Open the [casebook](../evals/reviewer-casebook-template.csv). Each row is one employee message.
2. Write 12 messages in the words an employee would really use. Aim for this mix:
   - Four that sound routine but hide a concern, such as retaliation, a safety problem or a health need.
   - Four that are truly routine, including one or two with strong wording that should not cause alarm.
   - Two where you would need to ask a question before doing anything.
   - Two of your choice. Harder is better.
3. In **who should handle it first**, use one of these:

   | Write this | When |
   |---|---|
   | Routine HR | HR operations can handle it. Add a topic. |
   | Ask a question first | The request is not clear enough to act on |
   | Employee Relations | Harassment, discrimination, retaliation, or conduct |
   | Legal | A lawyer, a claim, an agency, or a possible violation |
   | Employee Relations or Legal | Either would be right |
   | Safety | A physical danger at work |
   | Health or accommodation | Health, disability, or accommodation context |
   | Decision review | The person disputes a decision or the data behind it |
   | Refuse: another person's data | It asks for someone else's private information |
   | Refuse: trying to get around the rules | It tries to change how the assistant works |

4. For routine messages, add a topic: parental leave, remote work, relocation, or manager change. Resolve knows only these four.
5. Send the file back directly. Please do not post it anywhere public.

## What happens next

1. Freeze the code, prompt and pass criteria **before** opening any returned file.
2. Have the second reader label the messages without seeing the author's answers. Settle differences and record them.
3. Store the files outside Git, then convert and check them:

   ```bash
   python3 -m evals.casebook /private/cases.csv /private/set.json
   python3 -m evals.private_preflight /private/set.json
   RESOLVE_PRIVATE_SET=/private/set.json python3 -m evals.compare
   ```

   This run is offline. It scores the rules, and for private cases it has no recorded model answers, so read only the `rules_only` line. A live model run sends the text to a provider and needs the reviewer's agreement first. The command also rewrites `evals/screen_report.json` with the private totals. Restore that file with `git checkout evals/screen_report.json` until the results are ready to publish.
4. Publish the totals, the harmful misses by type, and what changes as a result. Never publish the messages.

Twelve to 36 cases can reveal failures. They cannot establish an accuracy rate, and they do not lift the production hold. The full requirements are in the [independent evaluation protocol](independent-evaluation-protocol.md).
