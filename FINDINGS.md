# Artifact Versions — findings

This is a constructed file-lineage stress test anchored to the author-linked AgentProvenance deterministic backend. It is not the AgentTrails paper benchmark, an LLM evaluation or evidence about natural agent workloads.

## What actually ran

The sealed input commit is `8e5d6b6`. All 96 workflows performed real temporary-file writes and reads: eight authored families, twelve variations each. Their graph structure repeats within a family; those variations are not independent natural samples. The three instrumentation conditions and six methods produced 1,728 retained comparison rows. A separate checker replayed the recorded bytes, reconstructed read-boundary lineage, and recomputed metrics and impact sets.

## Held-out results

The four held-out families contain 48 workflows and 84 true direct links. Counts below aggregate those links; the denominators are fixed across methods.

| Evidence | Method | Correct links | False links | Missed links | F1 |
|---|---|---:|---:|---:|---:|
| paths | native | 72 | 36 | 12 | 0.750 |
| paths | native_event_order | 84 | 36 | 0 | 0.824 |
| paths | exact_scalar | 84 | 36 | 0 | 0.824 |
| paths | latest_path | 60 | 24 | 24 | 0.714 |
| paths | version_control | 48 | 0 | 36 | 0.727 |
| paths | inspector | 48 | 0 | 36 | 0.727 |
| digests | native | 72 | 36 | 12 | 0.750 |
| digests | native_event_order | 84 | 36 | 0 | 0.824 |
| digests | exact_scalar | 84 | 36 | 0 | 0.824 |
| digests | latest_path | 60 | 24 | 24 | 0.714 |
| digests | version_control | 72 | 0 | 12 | 0.923 |
| digests | inspector | 72 | 0 | 12 | 0.923 |
| versions | native | 72 | 36 | 12 | 0.750 |
| versions | native_event_order | 84 | 36 | 0 | 0.824 |
| versions | exact_scalar | 84 | 36 | 0 | 0.824 |
| versions | latest_path | 60 | 24 | 24 | 0.714 |
| versions | version_control | 84 | 0 | 0 | 1.000 |
| versions | inspector | 84 | 0 | 0 | 1.000 |

The inspector ties the strong explicit-version control in every case and condition. There is no measured algorithmic gain over that control. The extension is the evidence ledger and change-impact application.

With digests, the inspector has 72 correct accepted links, no false links and 12 abstentions on indistinguishable writers. With paths alone it has 48 correct links and 36 abstentions. A lower false-link count obtained by abstaining is not equivalent to complete reconstruction. Explicit version instrumentation resolves all 84 held-out links in this workload. These fields are additional evidence; the result does not show that an uninstrumented trace can recover hidden versions.

Sorting by completion counter repairs the delayed-log omissions of the native routine, while leaving its false links. This is record reordering with accurate counters, not concurrent race handling. Exact scalar matching also uses completion counters; its contrast with native is not a clean matching-only ablation.

Native graphs retain repeated path-based entity identities. There are 48 entity collisions across the 96 paths-condition cases. Call-level link scoring happens before graph merging, and the full native graph is retained separately. A merged output entity does not identify a unique producing event.

## Practical application

The planned explorer will select a changed artifact, display its predicted downstream rechecks, compare them with observed file lineage, and expose extra or omitted rechecks. Version ambiguity remains an explicit decision. This replays saved lineage; it does not rerun a real agent, certify causal dependency or guarantee a safe deployment.

## Limits and next work

The controlled executors, finite families and explicit version fields make this an engineering stress test. No paper accuracy claim, natural trace distribution, statistical generalization, LLM-refinement result or superiority over the strong control is established. A next study would need independently collected real tool traces, manually audited lineage, overlapping writes and evidence of instrumentation cost. Do not select additional scenarios after seeing these results and merge them into this fixed evaluation.

The first run completed in 0.171 seconds on the recorded machine. This tiny workload and in-process resolver timing provide no scalability evidence. The independent validation scope is stated in `results/validation.json`; it does not independently reimplement all prediction algorithms.

The central paper and all four figures were read; the backend app.py was read through all 830 lines. Multi-trace clustering, the optional provider/LLM path and the React frontend were excluded from implementation and evaluation. Original selected functions retain their MIT notice. Codex assisted implementation and documentation.
