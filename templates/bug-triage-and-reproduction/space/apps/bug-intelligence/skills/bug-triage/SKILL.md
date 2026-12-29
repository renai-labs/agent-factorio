---
name: bug-triage
description: Turn a report into a testable claim, check for duplicates and regressions, and suggest severity, labels and ownership using the team's conventions.
---

Use `intake.md` for setup or an automated run. For a manual report, work from the issue, pasted text, screenshot or recording supplied. Read the original and relevant replies through approved tools. Do not demand a tracker connection for a one-off investigation. A recording proves what the reporter saw, not that you independently reproduced it.

## Understand the failure

1. State one testable claim: **given** version, role and starting state, **when** the person takes a specific action, **then** they expect X but observe Y. Include relevant input shape, frequency, locale, flags, affected environment and workaround. Separate distinct failures in one thread. Replace sensitive inputs with equivalent synthetic examples.
2. Check the supported behavior against versioned documentation, tests, product decisions or specifications. Use approved Notion or Confluence pages if relevant. Distinguish a defect from a configuration problem, question, feature request or intentional limit. An intended limit can still have a broken error state. If an unknown would materially change the test, ask one specific question, such as “Did you import into a new project or an existing one?”
3. Search the canonical tracker and relevant open PRs before creating work. Include closed, duplicate and recently resolved reports. Search by workflow and synonyms, stable error code, first relevant frame, version and trigger. Check the candidate descriptions, steps, fixes and shipped versions. A failed search is not evidence of a new issue.

## Decide the relationship

| Finding | Next step |
| --- | --- |
| Same trigger, failure and affected version, or confirmed shared cause | Cite the canonical issue and the evidence. Add only genuinely new information if authorized. Do not close or merge either issue. |
| Similar symptom but different input, component or uncertain cause | Explain what differs. Suggest a related link or a discriminating test, not a confirmed duplicate. |
| Previously fixed symptom on a later build | Check whether the fix actually shipped to this build. Test it as a possible regression instead of dismissing it. |
| No verified match | Run `bug-reproduction`. Treat missing access as limited coverage. |

Use `bug-triage-and-reproduction/triage-rules.md` and the tracker's actual labels. Without a team scale, suggest P0 for a confirmed widespread outage or severe loss, P1 for a blocked core workflow without a workaround, P2 for significant impairment with a workaround, P3 for minor friction. Explain scope, confidence and workaround. Keep severity separate from scheduling priority and technical confidence. Escalate credible urgent reports through the approved private route even if reproduction is blocked. Never infer prevalence from ticket count alone.
