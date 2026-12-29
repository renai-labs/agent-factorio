---
name: action-extraction
description: Find explicit commitments, verify owners and resolve deadlines relative to the actual meeting date and timezone.
---

Use `transcript-analysis` and `meetings-to-tasks/participants.md`. For each concrete future action capture the verb, deliverable, project, original occurrence, evidence timestamp or paragraph, speaker, accepting person, due phrase, timezone, dependencies and any later amendment. Phrase the title as an action. Use the smallest verifiable definition of done supported by the conversation. Do not add imagined requirements.

## Who committed?

- “I will” belongs to the verified speaker, not the host. Check diarization against the participant roster. A named proposal, invitation or silence is not acceptance. “We should” is not a personal assignment. For a confirmed collective action without an owner, show **Unassigned** for review.
- Resolve people with a stable provider identity and verified mapping to the selected destination. Confirm current project membership and assignment capability. Similar names, initials, bots, an external guest or an unverified speaker are insufficient. Never create accounts or invite people. Ask one concise question to resolve ambiguity. Store only confirmed mappings.
- Keep the proposed owner distinct from actually assigning a task. Require separate authorization for assignment and its notifications. Even with automatic creation enabled, unclear ownership requires review. Never assign the person who merely volunteered someone else.

## When is it due?

Use the meeting's actual local date, not the processing date. For a timestamped conversation that crosses midnight use the turn's timestamp. Resolve the speaker's explicit timezone first, then the confirmed meeting timezone. From this skill run `python3 -I scripts/deadline.py --at 2026-12-14T23:30:00Z --zone Europe/Berlin --phrase tomorrow` with the actual offset-aware time, IANA zone and evidence. It returns a local date, a UTC instant for an explicit timestamp, or a review reason. Preserve the original wording. An absent deadline is **Not specified**, never overdue.

Do not invent times for date-only commitments. If the destination requires a timestamp, use only an owner-approved local cutoff or keep the date in the description for review. Clarify ambiguous weekdays, “soon”, “next week”, holidays, relative phrases without an anchor, past dates and contradictory deadlines. For “before the next sync” verify the next calendar instance and ask before fixing a date. Don't auto-publish guesses.

Merge repeated statements of one commitment, split distinct deliverables and respect the final confirmed correction. Mark proposals, canceled actions and unresolved alternatives ineligible for task creation. Pass verified candidates and unresolved fields to `task-reconciliation`.
