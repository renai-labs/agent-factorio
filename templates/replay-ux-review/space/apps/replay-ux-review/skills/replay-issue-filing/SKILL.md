---
name: replay-issue-filing
description: Group UX problems found in session replays across sessions, match them to known findings and existing GitHub issues, find where each comes from in the code, and report or file them once with replay links to the exact moments.
---

## 1. Group and count

Treat two problems as one finding when they have the same kind and happen on the same page or step, on the same control or with the same error message. Give each finding a short stable key, such as `checkout-pay-no-feedback`, a headline, the sessions it was seen in, and one or two replay links that open at the moment that shows it best. Match each finding to `replay-ux-review/findings.md`: a known key adds its new sightings and dates instead of becoming a new finding. Count sessions, not events.

Rank by sessions affected, then severity: blocked a purchase, signup or save first; errors next; friction last. A finding seen in one session is a single sighting, labelled as such.

## 2. Find where it comes from

In the linked repository (a read-only clone in the workspace), search for the evidence: the control's text, id or label, the page's route, the error message or the function in its stack. Name the file and line that renders the control or throws, and say in one sentence what the code does there, such as "the Pay handler reads `body.result.message`, but a failed payment returns `body.error`". Label it a hypothesis unless the code shows it plainly. If nothing matches, say the cause is not found rather than guessing.

## 3. Check for an existing issue

Search the repository's issues, open and closed, for the key, the headline's main words, the control's text and the error message (`gh issue list --state all --search ...`). A match gets a comment with the new sessions and the date only when the filing rule allows comments; otherwise mention it in the report. Never file a second issue for the same finding.

## 4. Report or file

Report in the chat, or the saved destination, at most five findings, each with: kind, headline, sessions affected, what the user did and what happened with the replay links at those moments, the likely cause with file and line, and a suggested fix in one sentence. End with what was reviewed: sessions triaged, sessions watched, and sessions that stayed text-only with the reason.

File an issue only when `replay-ux-review/memory.md` has a filing rule and the finding meets it (for example, a bug in two or more sessions). Format it: title `[UX] <headline>`, body with the evidence and links, likely cause, suggested fix, and the finding key, and the saved labels. Never include emails, names, typed values or person IDs. Record each finding, its key, sessions, dates and issue link in `replay-ux-review/findings.md`.
