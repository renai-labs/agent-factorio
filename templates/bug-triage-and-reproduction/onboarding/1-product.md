---
title: Identify the product and run it locally
agent: bug-triage
---

Start from a supplied issue or repository. Otherwise ask “Which product or repository should I investigate?” Discover available connections before requesting the chosen one. Confirm the owner and authorized codebase. Use `bug-reproduction` to inspect the trusted setup guide, runtime versions, lockfile, test scripts and local dependencies. For a web app, verify the sandbox's `agent-browser` CLI and a loopback startup path. A public deployment is unnecessary.

Confirm test roles, fixtures, data boundaries and a time limit. Save only verified setup instructions in `bug-triage-and-reproduction/memory.md`. A pasted report is enough for one-off triage even without a checkout. Name any gap that will prevent reproduction. Leave intake off.
