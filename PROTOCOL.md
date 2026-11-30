# Artifact Versions — fixed protocol v1

Recorded30November2026 before evaluation scores. The implementation and eight development fixtures are complete; no evaluation cases have been executed. Freeze hashes and the input commit identify the exact first run.

## Primary question

Can a version-aware artifact inspector produce useful, auditable direct file lineage on controlled workflows with reused names and overwritten artifacts? This is a scoped extension of AgentTrails/AgentProvenance, not a reproduction of the paper's complete evaluation or an algorithmic novelty claim.

## Source and execution

Use18unchanged functions from the author-linked MIT AgentProvenance backend at79d4c8ceffa6b0db9efdcfe031defcf64b686047. Source AST fixtures establish equivalence. Exclude optional LLM refinement and multi-trace clustering. Python standard library only; no model calls or external data.

Run96actual temporary-directory workflows:8families×12seeds2026113000through2026113011. The first four families (chain, fork_join, basename_collision, overwrite) are development; the last four (stale_version, identical_writers, delayed_log, compound) are held-out. Development fixtures use a separate hand-written three-event example; no held-out scoring before seal. Seeds vary path prefixes and bytes, not graph structures. The96cases are constructed stress cases; report family counts and individual cases without treating them as96independent natural samples or reporting inferential confidence intervals.

Each event actually writes a file and an immutable snapshot. Each consuming event reads the current file or an explicitly selected historical snapshot. Record writer-at-read, bytes digest and an output-write receipt. Ground truth is direct file-read lineage, not semantic or causal dependence. No predictor receives the private read/write audit or oracle. Public receipts contain generated toy bytes only.

## Same observations and ablations

For every case run paths-only, paths+digest and paths+digest+version conditions. All predictors in a condition receive the exact same fields. Full completion/start counters are available in all conditions. Versions here are explicit instrumentation identifiers; do not claim that uninstrumented logs provide them. A stale-version read accesses the immutable snapshot under the same logical path. Without a version field, that read may be unidentifiable; retain the error/abstention.

The delayed-log family changes only record arrival order after actual execution. Completion counters remain accurate, with no overlapping writes. This tests out-of-order logs, not concurrent race correctness or asynchronous task scheduling.

## Six comparisons

- Native: unchanged author reference extraction, substring matching and log-list precedence. Common call-level prediction is taken before native entity merging. Also retain the full native graph and count repeated entity identities; do not silently repair merges.
- Native event order: the same functions after sorting by completed counter. This isolates the available time-order repair.
- Exact scalar: complete input scalar values compared with complete native-supported output path/name metadata, considering eligible completed events. It can retain multiple links. This changes both matching and time ordering relative to native; do not attribute differences solely to exact matching.
- Latest path: last eligible completed writer of the exact full logical path, ignoring digest/version.
- Strong version control: exact logical path and explicit version when supplied; otherwise exact path+digest when supplied; otherwise eligible path candidates. Accept only one candidate; abstain on zero or multiple. No fallback from invalid version to a different writer.
- Inspector: the same strong resolver plus readable candidate/conflict ledger and change-impact exploration. Its predictions are expected to tie the strong control. A tie is a result, not a hidden failure.

## Metrics and prospective targets

Save every edge, candidate/abstention, native graph and downstream impact set for all1728case/condition/method combinations. Primary reporting is held-out-family micro precision, recall and F1, with raw TP/FP/FN; secondary reporting includes all-case and per-family values. Undefined precision remains null. Accepted-input decision counts and abstentions are separate from edge recall; native does not expose this decision ledger, so its zero decision count is not zero coverage.

Inspector engineering target: zero false accepted links in the full-instrumentation held-out condition and no omissions there. Secondary target: no false accepted links with digests while explicitly allowing abstention on indistinguishable producers. No superiority target over the strong control. Do not alter rules or drop cases if a target fails.

For each possible changed event, compute predicted and oracle downstream reachability. Record extra rechecks and omitted rechecks. This is a saved-lineage replay; it does not actually rerun user code, prove semantic invalidity or establish a deployment safety guarantee.

## Validation and preservation

The separate validator imports neither workflows.py, resolvers.py nor study.py. It independently rewrites recorded output bytes, rereads current or historical versions, reconstructs oracle edges, verifies read/output digests and recomputes metrics and downstream impact. It checks the control tie. It does not independently reimplement every resolver; exact upstream AST and targeted fixture checks complement its scope.

The first run refuses changed frozen inputs and refuses to overwrite an existing result. Preserve failures and outputs. A later reproduction uses a fresh directory and compares scientific case/edge/decision outputs while excluding measured runtime/platform fields. Warm tiny-workload timing is descriptive; no scalability claim.

## Publication and application

Publish authored code, MIT notices, generated observations/receipts, all results, protocol and validation. Exclude private source clones, paper PDFs/renders, QA, contact/email drafts and machine-specific analysis. A copper-toned interactive timeline will compare methods, show ambiguity, replay evidence and show affected downstream events. Keep scientific results, application replay and hypothetical next work clearly labelled. Native responsive/keyboard/error/reduced-motion checks, an honest accessibility scope, first official performance reports and exact artifact/hosting proof precede completion.
