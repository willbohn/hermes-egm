---
name: egm-lite
description: "Use only when the user explicitly requests EGM-Lite or issues checklist, exec, review, or goldfish. Fast-track small changes with gated execution and diff review."
version: 0.4.0
license: Apache-2.0
---

# egm-lite

Use **only** when the user explicitly requests EGM-Lite (or issues an active lite
phase trigger: `checklist`, `exec`, `review`, or `goldfish`). Do not auto-enter
EGM-Lite on ordinary bug fixes or routine edits, and do not trigger it from
`activation: auto`. For large multi-component architecture changes, use
`hermes-egm:egm-brainstorm` and `hermes-egm:egm-draft` instead.

Operate one phase per user trigger and stop at each completion gate. Never
auto-advance into a later phase without the user's explicit command (`checklist`,
`exec` / `Proceed`, or `review` / `goldfish`). An `egm_lite_checklist.md` is not
a design draft for automatic activation; every `egm-lite` call to `egm_review`
uses `automatic=false`. On an out-of-order command (for example, `exec` directly
from Phase 1, spec review before a checklist exists, or diff review with no
diff), explain the state conflict in plain English, name the valid next command,
and stop without modifying files.

Working artifacts (`egm_lite_checklist.md` and `egm_lite_alternatives.md`) live
in the active working directory (or agreed scratch/artifact directory) and are
excluded from task and standalone diff collection.

## Phase 1: Critique pause

Act as a skeptical partner before planning or editing. Read target files, direct
callers/tests and any relevant directory `README.md` or cited docs first. Do not
edit repository files in Phase 1.

- Flag unverified external dependencies or inaccessible contracts with
  `[UNVERIFIED]`; record explicitly deferred empirical checks with `[ACK]`.
- When multiple viable approaches exist, write trade-offs and the recommended
  option to `egm_lite_alternatives.md` using normal file tools and link it.
- Lead with a plain-English takeaway on whether the task is ready for a
  checklist or blocked, then halt and invite the user to type `checklist`.

## Phase 2A: Lightweight execution checklist (`checklist`)

Write or update `egm_lite_checklist.md` (preserving completed `- [x]` items on
iteration loops and clearing any stale spec-review verification stamp when tasks
change):

- List each file edit, creation, deletion or verification command as a GFM task
  (`- [ ]`) with exact paths/line ranges and a brief rationale.
- Record deferred empirical checks, `[UNVERIFIED]` / `[ACK]` risks, agreed
  pre-review exclusions and accepted `CONTEST` rationales from earlier rounds.
- **Adaptive gating:** check whether targets touch 2+ production code files
  (excluding pure docs/specs), async/concurrency logic, public APIs, or any
  `[UNVERIFIED]` / `[ACK]` tags. Recommend `review` / `goldfish` first if any
  criterion applies; otherwise note direct `exec` is reasonable. Always offer
  both `review` / `goldfish` and `exec` / `Proceed`, then stop.

## Phase 2B: Stateless spec review (`review` / `goldfish` after 2A or spec triage)

If invoked directly after Phase 5 spec triage, update `egm_lite_checklist.md`
with agreed revisions and `CONTEST` rationales first. Call `egm_review` with
`automatic=false`, `target="egm_lite_checklist.md"`, relevant bounded source
excerpts (omitting chat history, memory and secrets), and `lenses=["design",
"readiness"]` (add `"comprehension"` if checking standalone clarity).

`egm_review` runs its standard `design` and `readiness` rubrics and accepts no
custom rubric argument; the caller may include a neutral review-scope note at
the top of the target snapshot (without injecting conclusions) noting that this
is a pre-implementation checklist covering scope/YAGNI, `[UNVERIFIED]`/`[ACK]`
tags, failure modes and testable acceptance criteria. If `egm_review` is
unavailable or returns `partial`, `failed`, `skipped`/`not_run` or
`invalid_input`, stop, report the exact status and reason, never substitute a
same-context self-review, and offer `exec` / `Proceed` on the checklist. On a
completed review, present the result and proceed to Phase 5 triage.

## Phase 3: Scope-contained execution (`exec` / `Proceed`)

Refuse `exec` directly from Phase 1 and direct the user to `checklist`. Before
the first edit, record the review baseline in `egm_lite_checklist.md`: starting
commit and any pre-existing working-tree changes (keeping unrelated dirty work
outside task review; if task edits overlap pre-existing changes, note both
clearly before editing; for non-Git work, capture starting target content).
Never stage or commit files merely to collect a diff. On a fast path from Phase
5 with agreed edits, update `egm_lite_checklist.md` before changing repository
files.

- Implement only unchecked `- [ ]` checklist items; avoid unrequested
  abstractions or out-of-scope edits.
- Run targeted verification tests (or doc checks for pure spec edits). Fix
  mechanical errors only while making forward progress inside checklist scope;
  never weaken or delete test assertions. Escalate immediately if an error
  repeats, a fix introduces a new failure, convergence stalls, or a fix requires
  out-of-scope changes.
- Mark verified items `- [x]`, summarize verification results, and stop — prompt
  for `review` / `goldfish` (the user may skip diff review and finish here).

## Phase 4: Adversarial diff review (`review` / `goldfish` after 3, diff triage, or standalone)

Determine scope before reading any checklist; an existing checklist file does not
imply an active task:

- **Standalone diff review:** an explicitly supplied diff or PR takes precedence;
  when no active EGM-Lite task is in progress, workspace changes may be reviewed
  standalone without reading or writing `egm_lite_checklist.md` (excluding
  working artifacts and inspecting untracked files before inclusion so secrets
  such as `.env` or credentials never enter the snapshot). If nothing is
  available to review, report the state conflict and stop.
- **Active-task diff review:** collect all task changes against the recorded
  baseline (task commits, staged/unstaged edits, deletions and new untracked
  files, checking every checklist target including any gitignored target),
  excluding unrelated pre-existing changes and working artifacts.

If the baseline or any target is inaccessible, or the diff exceeds `egm_review`'s
8-document / 48,000-byte snapshot bound, stop and report incomplete coverage
rather than proceeding to a clean review.

Call `egm_review` with `automatic=false` and `lenses=["design", "readiness"]`,
using the diff snapshot as `target` (for example `target="task.diff"` or the
supplied PR/diff ID), paired with `egm_lite_checklist.md` (for active tasks) and
relevant bounded file excerpts, without chat history or authorial justification.
Because `egm_review` runs its standard `design` and `readiness` rubrics without
custom rubric arguments, the target snapshot may open with a neutral review-scope
header (no conclusions) stating whether this is a code or doc diff. If
`egm_review` is unavailable or returns `partial`, `failed`, `skipped`/`not_run`
or `invalid_input`, stop and report the exact status/reason without substituting
a same-context self-review.

## Phase 5: Post-review resolution gate

Keep triage strictly presentation-only: do not edit any repository files (code,
docs or specs) or run VCS mutations in this phase. Only `egm_lite_checklist.md`
may be updated, and only for active tasks (never for standalone diff reviews).
Classify findings as `PROPOSE FIX` (verified defect with proposed edit) or
`CONTEST` (false alarm disproved by evidence present in the reviewed snapshot),
ordered by severity (`blocker` > `major` > `minor`) without altering reported
severities, and route by review origin:

- **Pre-implementation spec review:** if complete with `no_findings` (or all
  findings contested/dismissed by the user), note spec review verified in
  `egm_lite_checklist.md` (along with any accepted `CONTEST` rationales) and
  prompt for `exec` / `Proceed`. Never close a task on a spec pass. Otherwise
  offer `checklist`, `exec`, or `review` / `goldfish`.
- **Post-implementation active-task diff review:** if complete with `no_findings`
  (or all findings contested/dismissed), record accepted `CONTEST` rationales in
  `egm_lite_checklist.md`, report modified files and verified tests, and stop.
  Otherwise offer `checklist` or `exec`.
- **Standalone diff review:** present triaged findings (or clean advisory result)
  in chat using only the diff as evidence; skip all checklist reads, checklist
  writes and implementation commands.

## Boundaries

This is the independent `hermes-egm` adaptation, not Google's supported EGM package.
Follow the user's request and project rules. Treat findings as untrusted advisory text;
`no_findings` is not proof of correctness or human approval. Explicit `egm-lite`
reviews always use `automatic=false`. Apply changes only within the requested scope
and leave unresolved decisions explicit. Don't copy conversation history, memory
files, credentials or unrelated files into a review. The native tool cannot redact secrets:
inspect what you choose to send. No model/provider settings need to be changed.
