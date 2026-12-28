---
title: Choose a machine size
agent: scanner
---

Confirm this is the new security space. Record its owner's verified Ren user ID in `settings.md`. Ask whether to keep the current machine or use an 8 vCPU / 8 GB E2B machine for larger reports. Explain a new build may take a few minutes. No change on skip or decline.

Only after explicit approval, inspect the current space and available machine templates. Reuse a compatible ready E2B template with `cpuCount: 8` and `memoryMiB: 8192`. Preserve the current placement, networking and access restrictions. Never resize a shared template. If necessary and authorized, create a dedicated template; otherwise ask an org admin to supply one and continue setup. Apply only a ready template to this space with `space_update`. Verify the saved selection; distinguish pending activation from a running upgrade. Record the result and finish this task.
