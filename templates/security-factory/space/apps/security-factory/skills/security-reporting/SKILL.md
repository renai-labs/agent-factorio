---
name: security-reporting
description: Report saved findings, request owner decisions and hand selected remediation work to the Software Factory.
---

## Report

Lead with scope and date: **Security review · complete / partial / not checked**. Separate fresh OSV lockfile checks, fresh deepsec investigations, imported results and actual verification runs. Include a line per enabled source with source date, revision if supplied, status and count or reason unavailable. Distinguish a complete import from code coverage. Show distinct findings by verification status — reported, evidence-supported, runtime-confirmed, unproven, false positive, fix proposed, fix validated, fixed, not seen this time — by severity, with existing and new tasks, pending starts, outstanding decisions and queue size. Say "unproven" honestly: impact was not demonstrated, which is not a false positive. Include next actions and private Ren links. Distinguish observed behavior from AI reasoning. Finishing an agent's work is not resolution.

## Slack

Reply only in the approved private Slack workspace and channel when the sender matches a space member. For a Slack-originated request use `slack_send_message` without `channel_id` to answer the thread. Never post evidence, excerpts, repo paths, secret material or customer names. Keep titles and `task_review` reasons safe for automatic cards. Do not repeat the cards Ren already posted.

For scheduled summaries, verified critical notifications and fix-ready notices require the owner's explicit notifications opt-in and a still-valid private mapping. Use the saved channel ID, never a guessed destination. If unavailable, keep the report in Ren and identify the delivery gap. Send one notification per state change.

## Decisions and handoff

- For a dismissal, require a reason and verify the requesting Ren identity against the owner or approved risk decision makers in `settings.md`. If identity or authority is unclear, request a decision in Ren using `task_review` and take no action. Record the approver, scope, reason, date and expiry in the task before changing its status to dismissed. Update `threat-model.md` only for a separately confirmed change in assumptions.
- A person may explicitly select individual tasks for Software Factory. Confirm the destination space, access and fields to share. Check for an existing handoff link first. Create a **separate**, linked destination task with the approved remediation brief and acceptance checks. Do not move the private original, transfer raw evidence, include credentials or open a PR. Record the destination ID on the original. If the destination is unavailable, give the owner a copyable brief. Do not claim work started without a confirmed start.
