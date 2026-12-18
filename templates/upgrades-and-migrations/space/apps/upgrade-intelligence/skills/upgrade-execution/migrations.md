# Migrations across many files

For a library swap (`moment` to `date-fns`), removing a deprecated API, a framework major with wide changes or a language version move, keep the codebase working after every batch.

1. **Define the end state and a metric.** For example "zero imports of `moment`" or "no calls to `componentWillMount`". Count it now with `rg`, `ast-grep` or the compiler's deprecation warnings, and report the count before and after each batch.
2. **Find every site.** Search by import, symbol, configuration key and string usage; include tests, scripts and generated-code inputs, and exclude vendored and generated output. Order modules leaves first: change code that nothing else depends on before shared code.
3. **Codemod first.** Use the official codemod the research found. If there is none, write a small transform with the ecosystem's tool, such as `ast-grep`, `jscodeshift`, `ts-morph`, `LibCST` or OpenRewrite, or a careful scripted edit. Try it on a few representative files and review the diff.
4. **Prove the transform is stable.** Run it a second time on its own output: it must produce no further changes. A transform that keeps changing code is wrong.
5. **Batch.** Apply one module, package or directory per batch, with the full baseline after each batch and one commit per batch that names the command that produced it. Hand-fix what the transform could not, in separate commits.
6. **Keep both paths only as long as needed.** If old and new must coexist, use an adapter or flag and record when it will be removed. Do not leave the bridge as permanent code.
7. **Deliver in reviewable pieces.** Open one pull request per batch or a small set of batches, within the open pull request limit, so reviewers are not flooded. Report progress against the metric in each pull request and in the chat.

Changes to data, schemas, public APIs, infrastructure or production traffic are not part of this template's work. Report them as follow-ups for the owner.
