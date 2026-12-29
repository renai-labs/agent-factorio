# Sandbox browser runbook

Use the installed `agent-browser` CLI in the **same sandbox** as the app. Run `agent-browser --version` and `agent-browser skills get core`. Standalone installations may lack the skills directory. In that case use this runbook and `agent-browser <command> --help`. If the executable or local Chrome is missing, report the environment blocker. Do not request a browser app or switch to a remote driver.

Use `bash scripts/browser.sh SESSION ACTION ...` from this skill for every browser command. Choose a unique `triage-` session per run and reuse that literal name across shell calls. The helper runs local `agent-browser` with an empty config, no inherited remote provider or saved login and loopback-only domains. Use a test role seeded by the application's local fixtures. Do not attach to someone else's browser. Keep all credentials out of arguments, evidence and logs.

Example sequence for a local application on port 4173. Replace the port and path with the verified ones. Each action below is a separate call. Read the snapshot before choosing a ref; never copy the sample ref blindly.

```sh
bash scripts/browser.sh triage-a71b2c open http://127.0.0.1:4173/import
bash scripts/browser.sh triage-a71b2c snapshot -i
bash scripts/browser.sh triage-a71b2c click @e4
bash scripts/browser.sh triage-a71b2c snapshot
```

Check that the loaded page belongs to this run and remains local. Wait for a meaningful UI condition, not an arbitrary delay. Get fresh refs after every change. Use `set viewport WIDTH HEIGHT` to match the report when applicable. For file inputs use `upload @ref PATH` with a synthetic fixture created in the sandbox. Test the normal UI, not a DOM modification. Start a new session for a clean retry and reset server-side state as well.

Capture just the evidence needed for the verdict. Use a private scratch path, not the repository or a public site. For a timing bug, `record start PATH.webm` before the flow and `record stop` afterward can show the sequence. Check for unrelated user data before retaining media. Inspect only the relevant console, error and request summaries. Never attach raw headers, cookies, full network logs or unredacted customer content.

```sh
bash scripts/browser.sh triage-a71b2c screenshot "$PROOF/failure.png"
bash scripts/browser.sh triage-a71b2c errors
bash scripts/browser.sh triage-a71b2c console
bash scripts/browser.sh triage-a71b2c network requests --type xhr,fetch
bash scripts/browser.sh triage-a71b2c close
```

Before counting an attempt, verify the server's health and a fresh page's ready state. Discard startup and reload races. Record the launcher, local origin and session used. Verify files exist and show the claimed state. If recording, stop it before closing. Always close only your own named session. Check shutdown using `agent-browser session list` only; a snapshot or other page probe can relaunch Chrome. Explain how to start the app and navigate to the local path in the handoff; a loopback URL alone is not shareable evidence.
