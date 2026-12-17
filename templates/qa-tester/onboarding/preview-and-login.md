---
title: Set the preview URL and a test login
agent: tester
---
Ask the owner two questions:

1. Where does a pull request's preview deploy? Ask for one example URL, or the pattern, such as `https://pr-<number>.preview.example.com`. If their previews post a link on each pull request, the tester finds it there.
2. Which test account can the tester sign in with? Ask for an account made for testing, never a real customer's account.

Save the pattern and the test login in space memory, in `qa-tester/memory.md`. Tell the owner that everyone in the space can read memory, so the account must be one made only for testing.

Open the example preview with `agent-browser` in your sandbox and sign in, to check both. Before its first use, run `agent-browser skills get core` and follow it. Tell the owner the result in one sentence. Mark this task done.
