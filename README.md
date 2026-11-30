# Artifact Versions

An executable provenance stress test and interactive change-impact inspector anchored to AgentTrails and the author-linked AgentProvenance implementation.

- Application: https://harsh23kashyap.github.io/artifact-versions/
- Fixed experiment: [PROTOCOL.md](PROTOCOL.md)
- Actual results and limitations: [FINDINGS.md](FINDINGS.md)
- Verification and browser audit: [QUALITY.md](QUALITY.md)

The experiment executes 96 small filesystem workflows from eight authored families. Three instrumentation conditions and six methods produce 1,728 retained comparison rows. These are constructed stress cases, not a natural agent benchmark or a reproduction of the paper's complete evaluation. The inspector ties its strong version-aware control. Its extension is the evidence ledger and downstream-recheck application, with ambiguous writers retained as abstentions.

## Reproduce

Python 3.11 or later and Node.js for the optional JavaScript syntax check; the experiment uses only the Python standard library. The original run records its exact Python/platform identity in results/study.json. No model, API key or external dataset is needed.

```sh
python3 -m unittest discover -s tests -v
python3 validate.py
python3 scripts/reproduce.py
python3 website/build.py
python3 website/check_projection.py
node --check website/app.js
python3 -m http.server 8000 --directory website/dist
```

Open http://localhost:8000 . The source-equivalence fixture retrieves one pinned primary-source file from the author repository if a private source clone is absent, verifies its whole-file SHA-256, and compares the selected function ASTs. It executes no provider, server or environment-loading code from that source. All selected functions retain their MIT notice and origin record.

The fresh reproduction executes new temporary-file workflows, independently replays the byte receipts and compares every scientific case/edge/decision/impact record. It leaves the first study unchanged. Timing/platform fields are excluded from equality; this is reproducibility evidence, not additional independent natural samples. study.py refuses to overwrite the first result and checks every frozen input. Do not delete a result to make a rerun appear original.

## Application boundaries

All browser observations come from validated saved results. Selecting a changed event previews descendants inferred from direct file reads. It does not execute an agent, rerun a pipeline, prove semantic dependence or guarantee safe deployment. Full generated write/read receipts and original native graphs remain in the downloadable study. The browser projection omits only raw native graph bodies and per-call timing.

The native deterministic routine uses log order. A separate completion-order control exposes that assumption. Explicit version IDs and digests are instrumentation; identical bytes alone cannot identify a unique producer. Native entity collisions and call-level scoring are reported separately.

Authored code is MIT; selected upstream functions retain their MIT license. See THIRD_PARTY_NOTICES.md. The paper PDF, rendered figures, private research notes, QA and email drafts are excluded. Codex assisted implementation and documentation.
