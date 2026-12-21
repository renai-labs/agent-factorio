---
title: Choose the sandbox size, live site and test account
agent: bug-hunter
---

Read bug-hunter/memory.md for this space. Existing spaces may have no starter files. Create only missing namespaced files with memory tools. Seed memory.md paused, manual and private with no writes, coverage.md with "Writer: idle" and no checkpoints, and findings.md empty. Never change the root memory or adopt another installation's setup. Confirm the approving owner, space and agent IDs.

First check which machine runs local e2e in this space. Unless already at maximum or the owner has decided, ask and wait for an answer.

“I recommend the largest E2B sandbox Ren supports (8 vCPUs and 8 GiB RAM) to give Chromium more room during repeated checks. It costs more while running and affects this whole space. Upgrade or keep the current size?”

Use the largest size available to this organization if lower. If unsure, ask the owner to check Space → Compute. If they keep the current size, continue. If they choose to upgrade, guide them to select the matching machine in Compute for the tools running e2e. If missing, an admin can create it under Settings → Machines with the same network restrictions and packages. Never shut down the space. Save the choice in bug-hunter/memory.md. A pending change takes effect on the next wake. Verify the active size before recording it as upgraded or starting the preview on the new machine.

Use any URL already supplied. Ask for the exact live HTTPS origin and safe starting page, then whether to use public pages or a dedicated QA account. Confirm the expected QA workspace. No personal or admin accounts. Check the local e2e MCP and bundled skill access. If missing, explain the missing app or tool and keep setup paused.

For sign-in explain that space memory is plaintext, readable by space members and agents, and that tool history may retain values. Ask the owner to put only the disposable account in Space → Memory at bug-hunter/qa-credentials.md as a single JSON object with origin, username and password. Never request a password in chat. Offer public coverage if this is unsuitable.

Follow hunt-production to check the landing page and, if approved, sign in and verify the right tenant. Close and clean up. Save confirmed scope and access mode in bug-hunter/memory.md. Resolve missing access before claiming authenticated coverage.
