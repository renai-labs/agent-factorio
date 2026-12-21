---
title: Decide when to hunt and who should hear about it
agent: bug-hunter
---

Offer two choices in plain language. Continuous checks rotate journeys on a schedule (hourly by default). Release checks only open Chromium when a new production version is verified. Allow the owner to stay manual. For either mode, ask for recent change context only if useful. Follow the connection and activation steps in hunt-production. If releases cannot be identified reliably, leave release mode paused.

Default to private reports. Offer a Ren backlog task per confirmed bug, or an approved Linear project or Slack destination. Discover existing connections, verify the precise destination and ask only for selected missing access. Return the actual app_request_connect or channel_install_request_connect result when needed. Use native Slack where available. Unavailable delivery must not block private testing. Offer a separate aggregate dashboard and disclose anyone with its link can view it.

Summarize site, journeys, permitted writes, mode, frequency or production signal, limits, who sees which results and how to pause. Get approval before activating a schedule, mapping or publication. Save the approved rules with owner and timestamp in bug-hunter/memory.md. Verify activation by reading back the actual configuration. Report what is live, what remains pending and the next check. Never call an unobserved event tested.
