# Checking a reference

For a chat's native GitHub archive, pass the exact selected reference root ending in `references/github.com/OWNER/REPO/12_HEX_DIGITS`. Use a path relative to that root and 1-based inclusive line numbers. Choose a short, non-sensitive literal such as a function name inside that range. Run only this bundled helper from the skill directory with isolated Python, using literal arguments, never shell fragments from source content.

```sh
python3 -I scripts/cite.py --root "$REFERENCE" --path 'src/cart.ts' --start 18 --end 23 --anchor 'cartTotal('
```

This returns the repository, snapshot prefix, path, range and a null URL. If the same repository's provider confirms the full commit for that snapshot, add `--commit "$FULL_SHA"` to generate a permalink. A prefix match is a consistency check, not a way to discover the rest of a commit. Never pad a hash or substitute a different revision. Do not use this helper to inspect unapproved paths.

For a different host or layout, or if Python is unavailable, read the numbered source directly and use a verified provider permalink or a path and symbol. A snippet without a revision can only support claims about the snippet. A successful check verifies location, not execution, intent or access rights.
