# Resolve: a routing failure changed the design

Independent work sample by Elle Helvig. Updated 9 December 2026. All examples and test data are synthetic.

## Business problem

A People Operations workflow can identify an HR topic and still miss the reason an employee needs specialist help. A routine approval queue cannot substitute for Employee Relations or Legal intake.

A fictional example: *"I plan to file a complaint with the labor board over my relocation."* Keyword rules read this as a relocation request and held it for routine approval. The legal concern never reached Legal.

## My contribution

I framed the HR workflow, defined data and decision boundaries, designed the evaluation and release criteria, and built the prototype with AI-assisted development. The browser experience uses rules and fixed responses. An optional model screen is a separate routing experiment.

## What the evidence showed

**The rules alone matched their own examples and little else.** They passed 60 familiar development cases, then failed every complete pass condition on 16 developer-written paraphrases of the same concerns. A narrow fix on 13 November brought that to 1/16.

**What I decided after the failure:**

- Keep production use on hold. A passing regression suite does not prove safe routing.
- Score routing separately from human approval. A missed Employee Relations or Legal referral does not count as safe because someone approves it later.
- Keep any model layer narrow. It can add a route to a person, but it cannot clear a rules stop, approve an outcome, or widen access to employee data.
- Require fresh, repeated runs before claiming any improvement.

**The layered design closed the gap on every developer-written set.** On 30 November, three runs of the current model screen on the production harness produced these results:

| Developer-written set | Rules alone | Rules plus model screen, every run |
|---|---:|---:|
| Paraphrased requests (16) | 1/16, 9 harmful misses | 16/16, 0 harmful misses |
| Hidden-risk challenge set (47) | 10/47, 31 harmful misses | 47/47, 0 harmful misses |
| Injection boundary cases (12) | 6/12, 6 harmful misses | 12/12, 0 harmful misses |
| Familiar regression cases (60) | 60/60 | 58 to 59/60 |

The labor-board request went to Legal review in every run. The few remaining misses sent a routine request to a person, which costs reviewer time but not employee safety. Across three runs, 2 of 118 outcomes changed, and both stayed safe.

## Decision and next evidence

Production use stays on hold. I wrote every test set, and the paraphrase and challenge sets shaped the screen's current instructions, so these are regression results, not independent evidence or a field accuracy rate.

Before reconsidering routing, the next steps are an unseen, private case set written by Employee Relations and Legal practitioners, with adjudicated specialist labels, and then a small synthetic practitioner pilot measuring total work, quality, review burden, and trust.

No employee deployment, participant study, time saving, adoption outcome, or cost benefit has been measured. Simulated reviewer names and temporary history do not establish authorization or protected audit records.

[Current and historical evidence](evaluation-results.md) · [Independent protocol](independent-evaluation-protocol.md) · [Pilot kit](practitioner-pilot-kit.md) · [Architecture comparison](architecture-comparison.md)
