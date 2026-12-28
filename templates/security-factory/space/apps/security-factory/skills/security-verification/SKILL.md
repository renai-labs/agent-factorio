---
name: security-verification
description: Attach evidence-backed verification statuses to findings, run exploit-based verification in a disposable sandbox and validate evidence records.
---

Every finding carries exactly one current verification status, backed by evidence records. The distinction that governs this skill is **reasoning about what could happen versus observing what actually happened**: AI revalidation and static analysis support a finding; only an executed proof of concept in a controlled environment confirms impact. Failing to demonstrate an exploit does **not** make a finding a false positive — record it as unproven or insufficient and say exactly what is missing.

## Verification statuses

| Status | Meaning | Set by |
|---|---|---|
| `reported` | Saved from a source; nothing beyond the source report | scanner |
| `evidence-supported` | Non-runtime evidence supports it: deepsec revalidation reasoning, static corroboration, owner-supplied external validation | scanner, triage, verify |
| `runtime-confirmed` | An exploit plan ran against the exact revision in a disposable sandbox under network-namespace isolation, with the owner's approval recorded, and the impact was observed | verify |
| `unproven` | Verification was attempted and impact was not demonstrated or evidence was insufficient — never treated as a false positive | verify |
| `false-positive` | Evidence shows the finding does not hold, with the reason and evidence reference | verify, or a person |
| `fix-proposed` | A candidate patch is attached and regression-compared | fixer |
| `fix-validated` | The patch applied in a disposable copy: the exploit no longer demonstrates impact **and** the ordinary tests pass | verify |
| `fixed` | The change landed on the configured branch and was re-checked at that revision | verify, scanner |

Rules: a status stands only for the revision its evidence names — when the finding's revision advances, the status reverts to `evidence-supported` at best until re-verified. AI reasoning never produces `runtime-confirmed`. Tests passing alone never produces `fixed` or `fix-validated`. Each transition appends one line to the task: date, actor, status, evidence reference. Prior statuses and evidence are never deleted; superseded evidence stays for audit.

Record the status as a task label `verification/<status>` (one at a time, replacing the previous) and keep the current status line first in the task description. `findings` tasks start at `reported` or `evidence-supported`.

## Evidence schema

Every observation is a JSON record with `schema` `ren-security-evidence/1`:

```json
{
  "schema": "ren-security-evidence/1",
  "kind": "exploit-run | test-run | environment-setup | external-validation",
  "finding": "<fingerprint>", "actor": "verify | fixer | scanner | owner | external",
  "observedBy": "runtime-execution | ai-reasoning | static-analysis | external-report",
  "status": "complete | incomplete", "outcome": "impact-confirmed | …",
  "revision": "<full sha>", "runId": "<id>",
  "environment": { "type": "disposable-sandbox", "instance": "started | attached",
                   "isolation": "network-namespace | inherited | unavailable | none",
                   "baseUrl": "http://127.0.0.1:PORT",
                   "setup": {...}, "startCommand": [...], "readiness": {...}, "syntheticData": true },
  "approval": { "approver": "usr_…", "taskId": "…", "decidedAt": "<iso>" },
  "steps": [...], "startedAt": "<iso>", "finishedAt": "<iso>",
  "sanitized": true, "provenance": { "reference": "…", "receivedAt": "<iso>" },
  "artifacts": [ { "name": "screenshot.png", "sha256": "…", "path": "…" } ]
}
```

Attach sanitized records to the finding task; larger artifacts (logs, screenshots) go with the task with name and SHA-256 listed in the record. Preserve provenance and timestamps; never edit a received record. Validate every record before relying on it:

```sh
python3 -I scripts/evidence.py validate record.json --commit FULL_SHA --finding FINGERPRINT
```

`valid` means usable for this revision. `stale` means it belongs to another revision. `invalid` means malformed, overstated or unsanitized — never present it as evidence. The validator enforces the hard claims: `impact-confirmed` requires a helper-started instance under network-namespace isolation with a recorded owner approval; external observations require provenance; `fixValidated: true` requires the patch digest and the baseline→candidate transition; artifact checksums are verified when the artifact is reachable. Never store or forward credential values; records hold variable **names** and redaction markers only.

## Automatic environment setup

On first runtime verification for a repository, infer the setup from the trusted revision — README, package manifests, Dockerfile, Compose, Procfile. From this skill's directory:

```sh
python3 -I scripts/environment.py --repo /absolute/checkout --commit FULL_SHA
```

The plan it returns is **inferred, never executed** — it names setup and start candidates, ports, health endpoints and environment variable names, with confidence and gaps. Try the candidate in a disposable sandbox, keep what works, and save the confirmed setup, start command, port, readiness path and variable **names** in the matching `run-app.md` section as reusable configuration. Synthetic data and test accounts only; secrets come through Ren's credential flow by name, never in chat or files. An unavailable or ambiguous plan is recorded with its gaps; do not guess silently and do not block onboarding.

## Exploit generation and execution

Generation is the agent's work: from the finding's evidence and the running app's behavior, write a plan with `schema` `ren-security-exploit/1` — named steps, each an HTTP request **relative path** plus expectation, marked `impact: true` when its expectation demonstrates the suspected impact. Reference credentials only as `${NAME}` variables declared in the plan's `env` with `synthetic: true` — credential headers (Authorization, Cookie, `x-api-*`, session/CSRF headers) must use a `${NAME}` reference; literals are rejected by the helper, and the evidence validator rejects any unredacted value for them. Demonstrate impact minimally: read one unauthorized record, never bulk extraction, destruction, persistence or lateral movement. Every plan must carry owner approval in its `approval` block — the approving Ren user ID, the approving task ID and the decision date — and the approver must be on the configured approver list (`settings.md` → *Exploit verification approvers*); obtain it through `task_review` before writing the plan, and never approve your own work.

Execution is the helper's work, and its guarantees are enforced by the helper, not by instructions:

```sh
python3 -I scripts/exploit.py --repo /absolute/checkout --commit FULL_SHA --plan plan.json \
  --journal /absolute/journal --actor verify --allowed-approvers usr_XXXX,usr_YYYY \
  --start '["npm","start"]' --setup '["npm","ci"]' --port 8080 --ready-path /health
```

The instance runs inside a fresh **user and network namespace**: it can reach only its own loopback interface, never other hosts or networks. The helper refuses to run when that isolation is unavailable, and an `--attach`ed instance can explore behavior but its confirmed impact is downgraded to `insufficient-evidence` — `runtime-confirmed` requires a helper-started, network-namespaced instance. The disposable snapshot workspace is removed when the run ends; only the journal and the evidence remain. Requests go to `http://127.0.0.1:<port>` only. Use `--attach http://127.0.0.1:PORT` only for an instance this space started, and never pass an approver who has not actually decided. To validate a fix, add `--patch` and pass the candidate diff on stdin: the helper runs the plan on baseline and candidate snapshots and records the transition. A run where the baseline does **not** demonstrate impact cannot validate a fix — it is insufficient, not a pass.

Read the record's `outcome`: `impact-confirmed` (set `runtime-confirmed`), `impact-not-demonstrated` (set `unproven` — never `false-positive` without separate positive evidence), `insufficient-evidence` or `skipped` (record why; state what would settle it), `error` (fix the plan or environment and retry once, then report). Interrupted runs leave `.partial-*.json` in the journal; the next run records their IDs as `superseded` — mention them, never overwrite them. For `--patch` runs the record carries the baseline→candidate transition and a mechanical `fixValidated` flag: true only when the baseline demonstrated impact and the candidate no longer does. A baseline that did not demonstrate impact cannot validate a fix, whatever the candidate did.
