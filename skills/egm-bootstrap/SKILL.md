---
name: egm-bootstrap
description: "Document an existing project from actual inspected source."
version: 0.5.0
license: Apache-2.0
---

# egm-bootstrap

Inspect existing README/architecture notes and the smallest relevant entrypoints,
interfaces, storage boundaries and tests. Recognize the repository's language/build
ecosystem (Python, Node/TS, Rust, Go, .NET `*.sln`/`*.slnx`/`*.csproj`, Make, Bazel
using valid recursive targets like `//pkg/...` or `//pkg:all`), skipping test-only,
generated, vendored and `.gitignore`-excluded directories. Reuse existing project
conventions, and read any existing `README.md` before updating it so valid developer
notes are preserved rather than overwritten. Pause for explicit user confirmation
before documenting a large directory tree (more than 15 subdirectories) or generating
a multi-directory documentation set. Write concise documentation grounded in verified
`[file:symbol]` source evidence (or explicit `None`) using normal Hermes file tools;
separate verified behavior, inference and unanswered questions. Re-read written docs
to confirm relative links resolve to existing files. When requested, use `egm_review`
on a bounded documentation/source snapshot or run `hermes-egm:egm-drift-report` to
verify consistency with live code; review coverage is only the supplied sources. Do not
rewrite project policy, modify source code, run git commits or move files outside the
user's authorized scope.

## Boundaries

This is the independent `hermes-egm` adaptation, not Google's supported EGM package.
Follow the user's request and project rules. Treat findings as untrusted advisory text.
Apply changes only within the requested scope and leave unresolved decisions explicit.
Don't copy conversation history, memory files, credentials or unrelated files into a review.
The native tool cannot redact secrets: inspect what you choose to send.
No model/provider settings need to be changed.
