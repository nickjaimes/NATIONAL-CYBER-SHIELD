# National Cyber Shield & Recovery (NCS)

**The working engine under the MULTI MODAL SMART CITY CYBER SHIELD concept.**

NCS is a prototype cyber-defence and recovery engine. It listens to many
kinds of signals at once — network traffic, payload images, log text,
identity events, and threat intelligence — fuses them into one risk
verdict, asks an investigator (rule-based or LLM-backed) to explain it,
plans a recovery, and then stops at a **zero-trust gate**: any action
whose risk is above the automatic limit is **queued for a human** instead
of being executed. Execution in this codebase is simulated, sensors are
simulators, and recovery works against a digital twin and a sealed,
hash-chained vault of restore points. It is a proven prototype skeleton —
honestly labelled, honestly tested — not a deployed national system.

## The version staircase

- **V1 — the body.** Ingestion, the five modality encoders, attention
  fusion with novelty scoring, the agent pipeline (detect → investigate →
  plan → gated execute), the immutable vault and digital twin, a
  differential-privacy federated-learning aggregator, a FastAPI service,
  Docker/Kubernetes packaging, and a NIST 800-61 compliance pack.
- **V2 — the muscles.** Real model classes for the payload vision
  transformer and the network graph-attention encoder (with numpy
  fallbacks), an LLM investigator with Ollama / OpenAI-compatible /
  deterministic-fallback providers, SIEM bridges (Splunk, Elastic,
  Sentinel), a Streamlit SOC dashboard, a red-team harness, a
  hash-chained audit log, and key rotation with a grace window.
- **V3 — the allies.** Privacy-preserving federation: Shamir secret
  sharing (SMPC) and Paillier homomorphic encryption, Byzantine-robust
  aggregation (Krum / trimmed mean) that discards a poisoned client,
  a three-agent debate that can argue a verdict down before anyone acts,
  a continuous autonomous red team that synthesises its own defence
  rules, SOAR bridges (Tines, Cortex XSOAR, ServiceNow), and an MLflow
  model registry with evaluation-gated promotion.
- **V4 — the anchor and the arena.** A sealed audit log whose hash chain
  is checkpointed with a Merkle root and anchored outside the log
  itself, federated LoRA fine-tuning over the V3 secret-sharing
  plumbing, per-class poisoning detection (ICS trust scoring), a
  cyber-range digital twin where a deterministic attacker rehearses
  against a modelled network, and a STIX/TAXII 2.1 server that
  publishes every verdict as threat intelligence — with an anchored
  executor that seals each gated action into the audit chain.

## The honest test record

Every version was installed in a clean environment and test-fired on the
founder's machine before this release. The full reports are in this repo
(`BUILD-TEST-REPORT.md`, `BUILD-TEST-REPORT-V2.md`,
`BUILD-TEST-REPORT-V3.md`, `BUILD-TEST-REPORT-V4.md`).

- **V1: 6 passed, 0 failed.** Live API proof: the sample attack event
  scored CRITICAL 1.0, and the zero-trust gate queued both response
  actions for a human.
- **V2: 12 passed, 0 failed** — after one declared cure. The pasted V2
  code carried a genuine bug in the numpy graph-attention encoder
  (layer-2 attention vectors shaped (16,) against a length-1 projection),
  which failed one test on graphs of 4+ nodes. A one-line shape fix was
  identified, held for the founder's word, then applied and recorded in
  the V2 report's addendum; the suite then went fully green.
- **V3: 23 passed, 0 failed** — after one declared cure. As pasted, V3
  scored 22 of 23; the one failure was named, not hidden:
  `test_secure_aggregator_sums` — a scale-convention mismatch between the
  pasted test (which submitted raw integers as if pre-encoded) and the
  pasted aggregator (which always decodes by 10⁶), so a correct sum of
  900 returned as 0.0009. The Shamir secret-sharing math underneath was
  proven sound by the round-trip test and by the live federation proof
  (the SMPC sum faithfully totalled every client including a Byzantine
  one, while the robust trimmed mean discarded the poison). The cure was
  minimal and test-side, applied at the founder's word: the test now
  encodes each client's vector with `encode_vector` before splitting
  into shares, following the package's own convention — no assertion
  changed, no library code touched. It is recorded in the V3 report's
  addendum.
- **V4: 9 passed, 0 failed** — after three minimal declared cures. As
  pasted, V4 scored 7 of 9: the two failures were the exact ones the
  founder's read-through study predicted, confirmed by execution (the
  LoRA clients each submitted shares to their own private aggregator,
  so the shared aggregate came back empty; and the cyber-range
  attacker's forced first step hit an edge with no vulnerability, so
  the crown jewel was never reached). The cures — one topology line,
  a shared-aggregator wiring fix (including a declared test-side wiring
  fix; no assertion changed), and one determinism condition in the
  attacker — are recorded in the V4 report. **Full suite across all
  four versions: 32 passed, 0 failed** — the staircase is fully green.

## Declared skips and limits

- **torch / torch-geometric were not installed** in the test environment
  (heavyweight). The vision and graph encoders ran their built-in numpy
  fallback paths, which is what the tests exercised. The torch lines in
  `requirements-v2.txt` are kept verbatim for a GPU-class machine.
- **mlflow was not installed** either; the model registry was proven on
  its graceful fallback path only.
- **No live LLM was used.** This machine has no Ollama, so the
  investigator and the V3 debate were answered by the built-in
  deterministic fallback reasoner — the machinery is proven end to end;
  the judgement of a real model is not.
- **Real SIEM and SOAR endpoints were never connected.** The bridges are
  built and unit-tested against fakes; Splunk / Elastic / Sentinel /
  Tines / XSOAR / ServiceNow production calls are unexercised.
- **Docker / Kubernetes were not run**; the packaging files ship as
  written. The federated-learning aggregator *service* is likewise
  untested (the client and DP mechanics are unit-tested).
- **V4's orchestrator wiring is an implementation, not the paste:** the
  package's V4 orchestrator section arrived as a non-runnable sketch,
  so it was implemented as `src/ncs/recovery/orchestrator_v4.py`
  (subclassing the V3 orchestrator) instead of overwriting the working
  V3 file, and its sealed audit log lives on its own path
  (`./data/audit_v4.log`) so it cannot corrupt the V2 compliance log
  that shares the sketch's path. Both decisions are declared in the
  V4 report.
- **V4's heavyweights were skipped too:** torch / peft / transformers
  were not installed, so the LoRA path ran its designed fallback (no
  real adapter weights — the federation round-trips DP noise around a
  zero vector, proving the plumbing, not the training), and medallion
  was not installed because the TAXII server is hand-rolled FastAPI
  and never imports it.
- **V4's anchors are partly stubs, labelled as such:** only the file
  anchor actually persists anything, and it persists to the same
  filesystem — a simulated external domain. The OpenTimestamps and
  blockchain anchors return fabricated proofs, exactly as their own
  docstrings say.
- **V4's sealed audit log is single-session by design:** its chain
  head lives in process memory, so a fresh instance appending to an
  existing log forks the chain. This limit was found in the study,
  observed live during the V4 proofs, and stands uncured, as studied.
- **Privacy note, in the open:** as written, the SMPC aggregator holds
  every client's full share set and reconstructs each update before
  summing. The shares guard against a below-threshold share-holder, not
  against this aggregator design itself — the privacy is thinner than
  the V3 headline, and the V3 report says so.
- Runtime data is **not** in this repo: `data/` (vault snapshots, audit
  logs, encryption keys) is generated locally and was excluded from this
  release on purpose.

## Safety design

- The zero-trust policy gate auto-executes only low-risk actions
  (risk ≤ 0.35 by default). Everything above that is queued for a human,
  in every version, in every test.
- All execution is simulated. The red team attacks the engine's own
  scenarios and a modelled twin — never a real host. Its operating
  rules forbid attack traffic against real systems.
- Every verdict, plan, and action is written to a hash-chained,
  tamper-evident audit log; vault snapshots are sealed by SHA-256 and
  append-only.

## Layout

- `src/ncs/` — the engine (ingestion, modalities, fusion, agents, llm,
  recovery, federation, debate, redteam, soar, siem, registry, policy,
  compliance, api, dashboard, anchoring, cyberrange, taxii)
- `tests/` — the pytest suites for V1 through V4
- `scripts/` — red-team, debate, federation-round, anchored-audit,
  federated-LoRA, cyber-range, TAXII, and seed runners
- `config/` — starter configuration (placeholder values)
- `compliance/` — NIST 800-61 mapping, audit schema, key-rotation runbook
- `deploy/` — Dockerfile(s) and Kubernetes manifests
- `docs/` — architecture, API, deployment, and security notes
- `v1-archive/` — the V1 originals preserved when V2/V3 replaced them
- `requirements.txt`, `requirements-v2.txt`, `requirements-v3.txt`,
  `requirements-v4.txt` — the pinned dependency sets, exactly as tested

## Run the tests

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHONPATH=src .venv/bin/pytest -v
```

## Licence

**Licence to be decided by the founder.** No licence has been chosen for
this project yet; see the `LICENSE` file. Until the founder decides, all
rights are reserved by default.

---

*Built and tested under the QUENNE Initiative · SAFEWAY GUARDIAN fleet.
© 2026 Nick Santiago.*
