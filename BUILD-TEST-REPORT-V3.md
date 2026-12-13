# NCS — Build & Test Report V3

*Dec 13, 2026 (JST). Two stages, run under the founder's tap: "Climb to V3 as
soon as V2 passes." Stage 1 cured V2; only then did Stage 2 climb. Measured
numbers only; every fix, skip and placeholder is declared.*

Founding documents: `CODE-PACKAGE-NCS-V3.md` (this package) in
`~/workspace/multimodal-smart-city-cyber-shield-vision/`, alongside the V1/V2
packages. Prior reports: `BUILD-TEST-REPORT.md` (V1), `BUILD-TEST-REPORT-V2.md`
(V2, with the Stage 1 addendum appended).

---

## Stage 1 — the GAT cure (V2 made green)

**The bug (from the V2 report):** in `src/ncs/modalities/network_gat.py`,
`NumpyGAT.__init__` defined the layer-2 attention vectors `a2_src` / `a2_dst`
with shape `(hidden,)` = (16,), while `W2` projects node vectors to length 1 —
so `H[s] @ a_s` in layer 2 threw a matmul ValueError on any graph with ≥4
nodes, failing `test_gat_returns_signal`.

**The fix (one line class, nothing else in the file changed):** both vectors
are now shape `(1,)` — the output dimension of `W2`:

```python
self.a2_src = rng.normal(0, 0.2, (1,))
self.a2_dst = rng.normal(0, 0.2, (1,))
```

**Authorisation path:** the founder's tap on "Climb to V3 as soon as V2
passes" made V2-green the precondition of the climb; the cure was applied
under that word and recorded as an ADDENDUM in `BUILD-TEST-REPORT-V2.md`.

**Verification — full suite re-run after the fix:**

```
PYTHONPATH=src .venv/bin/pytest -v  →  12 passed, 0 failed
```

All six V1 tests and all six V2 tests pass, including the cured
`test_gat.py::test_gat_returns_signal`. Stage 2 proceeded on this green.

---

## Stage 2 — V3 layout

28 files written, exactly as pasted (exceptions declared below):

- `requirements-v3.txt` (verbatim on disk, torch-free but mlflow lines kept)
- Federation: `src/ncs/federation/smpc.py`, `homomorphic.py`, `byzantine.py`
  (new); `client.py` **replaced** by the V3 `FederatedClient` version — the
  V1 original is preserved at `v1-archive/client_v1.py.bak`.
- Debate (new package): `src/ncs/debate/base.py`, `rollmas.py`,
  `orchestrator.py`, empty `__init__.py`.
- Red team: `src/ncs/redteam/autonomous.py`, `continuous.py` (new).
- SOAR (new package): `src/ncs/soar/base.py`, `tines.py`, `xsoar.py`,
  `servicenow.py`, empty `__init__.py`.
- Registry (new package): `src/ncs/registry/mlflow_client.py`, `promoter.py`,
  empty `__init__.py`.
- Agent: `src/ncs/agents/debating_investigator.py` (new).
- Wiring: `src/ncs/recovery/orchestrator.py` **replaced** by the V3 version
  (`OrchestratorV3`: debating investigator + SOAR fan-out) — the V2 file is
  preserved at `v1-archive/orchestrator_v2.py.bak`. **Declared wiring
  addition:** the laid-out file appends a commented compatibility alias
  `Orchestrator = OrchestratorV3`, because `api/state.py` and
  `redteam/harness.py` import the name `Orchestrator`.
- Scripts: `scripts/run_federation_round.py`, `scripts/run_continuous_redteam.py`
  (as pasted); `scripts/run_debate.py` — **declared creation:** the V3 tree
  lists it but the paste gave no content; it was built faithfully from the
  inline `python -c` debate snippet in the paste's run instructions, with a
  header saying so.
- Tests: `tests/test_smpc.py`, `test_byzantine.py`, `test_debate.py`,
  `test_autonomous_redteam.py`, `test_soar.py`, `test_registry.py`.

Every new Python file passes `py_compile`.

## Install

Into the existing `.venv`: **phe==1.5.0** and **apscheduler==3.10.4**
installed clean (tzlocal 5.4.5 arrived as an apscheduler dependency).
**Declared skip:** mlflow==2.16.0 and mlflow-skinny==2.16.0 were NOT installed
(server-class dependency; the registry code and its tests are designed to run
on the graceful fallback path, and did). `requirements-v3.txt` on disk keeps
the mlflow lines verbatim.

## Test suite — full run (V1 + V2 + V3)

```
PYTHONPATH=src .venv/bin/pytest -v  →  22 passed, 1 failed  (23 tests)
```

Passed: all 6 V1 tests; all 6 V2 tests (incl. the cured GAT); V3 —
`test_shamir_roundtrip`, `test_trimmed_mean_rejects_outliers`,
`test_krum_rejects_outliers`, `test_negotiate_returns_consensus`,
`test_blocklist_blocks_destructive`, `test_red_agent_produces_ttd_and_rule`,
`test_soar_payload_has_mitre_and_evidence`, `test_sign_is_deterministic`,
`test_registry_falls_back_gracefully`, `test_promoter_gates_have_thresholds`.

**FAILED — reported exactly, NOT patched:**

- `tests/test_smpc.py::test_secure_aggregator_sums` —
  `assert abs(result[0] - 900) < 1.0` fails with `result[0] = 0.0009`.
  Root cause, in the paste itself: the test submits raw integers
  (`[100, 200]`, …) directly to `submit_shares` as if they were already
  encoded, but `SecureAggregator.aggregate()` always finishes with
  `decode_vector(result, scale=10**6)`, dividing the correctly reconstructed
  sum (900) by a million. The Shamir machinery underneath is proven sound by
  `test_shamir_roundtrip` (split 42 → any 3 of 5 shares reconstruct 42) and
  by the federation-round proof below, which uses `encode_vector` properly
  and round-trips correctly. The failure is a scale-convention mismatch
  between the pasted test and the pasted aggregator — a one-line-class cure
  exists on either side, and it waits for the founder's word, like the GAT
  cure did. Nothing was patched.

Only warnings: pydantic `datetime.utcnow()` deprecations, from the pasted
code itself, as in V1/V2.

## Proofs

### (a) Federation round — `scripts/run_federation_round.py`

4 clients submit SMPC shares (the 4th is Byzantine, sending +100 on every
coordinate); the script prints the naive secure sum beside the robust
trimmed mean. Measured output of the actual run (inputs are unseeded random,
so exact values vary per run):

```
SMPC sum (includes Byzantine): [97.568951, 100.126877, 100.112489, 99.995456, 96.047846]
Robust trimmed-mean:           [-0.423294, 0.427638, 0.251645, 0.276994, -0.962402]
```

The contrast is the proof: the SMPC sum faithfully totals everything —
including the poison (≈ +100 on every coordinate) — while the trimmed mean
discards the outlier per coordinate and lands back in the honest clients'
range. Secret sharing round-tripped the sums exactly (encode → shares →
reconstruct → decode).

### (b) Debate — `scripts/run_debate.py` (the paste's snippet, as a script)

Sample HIGH verdict (score 0.8, novelty 0.3, one network signal). Measured
consensus:

```
DebatePosition(agent_id='agent-2', verdict='uncertain', confidence=0.4,
               action=None, embedding=[0.46, 0.5, 0.4], rationale=<fallback text>)
```

**Declared:** this VM has no Ollama/OpenAI endpoint, so all three debate
agents were answered by the deterministic **FallbackReasoner**, exactly as
designed. Its keyword parser found neither "attack" nor "benign" in its own
output, so every agent argued "uncertain" at confidence 0.4, and the
vector-space negotiation selected agent-2's position with consensus
confidence 0.40. The fallback's known quirks (top modality reported as
"unknown"; its case-sensitive CRITICAL/HIGH check missing the lowercase
severity, so its advice reads "No action") are as written in the paste and
were not patched. What is proven: the debate machinery — three rounds of
argue-with-priors plus negotiation — runs end to end and returns a
well-formed consensus. What is not proven: debate quality with a real LLM.

### (c) Continuous red team — `scripts/run_continuous_redteam.py`

One scheduled round fired at the 1-minute interval; per-scenario log lines,
measured:

| Scenario | Detected | TTD |
|---|---|---|
| lateral_movement | True | 0.035 s |
| c2_beacon | True | 0.001 s |
| credential_stuffing | True | 0.001 s |
| benign_backup | **False** (correct — the innocent stays innocent) | 0.032 s |

Each scenario also auto-synthesised its heuristic rule (e.g.
`rule ncs-auto-c2_beacon { modalities = ['network', 'threat_intel']; … }`).
As written, an undetected scenario still records its elapsed time as TTD and
still synthesises a rule; reported as-is. The scheduler started, fired, and
was stopped cleanly.

### (d) Live API (uvicorn on 8080, V3 orchestrator via the alias)

- `GET /health` → `{"status":"ok","version":"2.0"}` — declared: the version
  string lives in `routes.py`, which V3 did not replace; the V3 change is in
  the orchestrator behind it.
- `POST /events` with the standard sample
  (`10.0.1.13 → 10.0.2.15`, both IOC-listed) →
  **severity CRITICAL, fused score 1.0, novelty 0.357, attribution
  threat_intel 1.0** — and the narrative is now the **debate consensus**:
  "Debate consensus: uncertain (confidence=0.40) … Recommended action:
  monitor", appended to the fused explanation by the DebatingInvestigator.
  Plain reading of that tension: the fused senses shouted CRITICAL while the
  fallback-voiced debate shrugged "uncertain" — the debate did not demote
  the severity (demotion needs a confident "benign"), and the **policy gate,
  not the debate, governs execution**: the plan (isolate_affected_hosts +
  restore_from_verified_pit, twin-rehearsed, db_reachable true, nothing
  isolated — the twin's as-written behaviour) had **both actions
  queued_for_human**. The guard held, as in V1 and V2.
- `GET /admin/audit/verify` → `{"valid": true}` — the hash chain, extended by
  this run's verdict and action records, verifies end to end.
- Server stopped afterwards; port 8080 confirmed free, no process remains.

## Declared items — complete list

- Stage 1 fix: `a2_src`/`a2_dst` shapes (16,) → (1,) in `network_gat.py` —
  authorised, minimal, recorded in the V2 report's addendum. Nothing else in
  that file changed.
- Wiring addition: `Orchestrator = OrchestratorV3` alias appended (commented)
  to the V3 `orchestrator.py` — required by existing importers.
- Created file: `scripts/run_debate.py`, built from the paste's inline
  snippet (tree listed it, paste gave no content); header declares this.
- Replacements: `federation/client.py` (V1 → `v1-archive/client_v1.py.bak`),
  `recovery/orchestrator.py` (V2 → `v1-archive/orchestrator_v2.py.bak`).
- Skipped installs: mlflow==2.16.0, mlflow-skinny==2.16.0 (declared decision,
  above). Consequences: the registry was tested only on its graceful
  fallback path; no MLflow server was run; the promotion gate's thresholds
  are test-proven as data, not exercised against a live registry.
- Installed but unexercised: `phe` — `homomorphic.py` compiles and imports,
  but the paste ships no HE test and no proof step calls it.
- Empty `__init__.py` files created for the debate, soar and registry
  packages, matching the tree.
- No other changes to pasted logic. The SMPC test failure is reported, not
  repaired; the fallback reasoner's quirks are reported, not repaired.
- Not exercised: real LLM debate (Ollama/OpenAI), the three SOAR sinks
  against live Tines/XSOAR/ServiceNow endpoints (only the payload shape and
  HMAC signing are test-proven), the V3 `FederatedClient` class against a
  live aggregator service (its SMPC path is proven via the aggregator
  directly), Docker/Kubernetes (V3 pasted no changes).

## Honest limits

V3 is a broader prototype, still a prototype. Its federation math genuinely
round-trips, but the SMPC privacy is thinner than the headline: as pasted,
the aggregator receives every client's full share set and reconstructs each
client's update individually before summing — the shares protect against a
share-holder seeing less than a threshold subset, not against this
aggregator design itself. The debate is proven as machinery, not as
judgement — on this VM its only voice is a keyword fallback that shrugged at
a CRITICAL verdict. The autonomous red team detects with the same
simulator-fed senses as V1. Executions remain simulated, and in every proof
the policy gate approved nothing. What is genuinely proven end to end:
Shamir sharing, Byzantine-robust aggregation, debate orchestration, the
autonomous red-team loop with TTD and rule synthesis, SOAR payload/signing,
the audit chain, and — for the third version running — the zero-trust gate.

---

## ADDENDUM — SHARED PUBLICLY (Dec 13, 2026)

At the founder's order ("share also V1,V2,V3"), the V1–V3 engine code was
published to a public GitHub repository:

- **Repo:** https://github.com/nickjaimes/NATIONAL-CYBER-SHIELD
- **Published:** the full tested tree — `src/`, `tests/`, `scripts/`,
  `config/`, `compliance/`, `docs/`, `deploy/` (Dockerfile + Kubernetes),
  `v1-archive/`, all three `requirements*.txt`, `docker-compose.yml`,
  `pyproject.toml`, `Makefile`, `.gitignore`, `.env.example` (placeholder
  values only), the founder's placeholder `LICENSE`, a new plain-words
  `README.md`, and all three BUILD-TEST-REPORT files.
- **Excluded on purpose:** `.venv/`, `data/` (runtime vault snapshots,
  audit logs, and the local encryption keys under `data/keys/`),
  `__pycache__/`, `.pytest_cache/`, and any `.env` file. A secret scan
  of the published set found no real credentials — only env-var lookups,
  constructor parameters, and obvious dev placeholders.
- **V4 is NOT published.** It remains in the founder's archive under his
  separate "keep it or study" order.

---

## ADDENDUM — SUM-TEST CURE APPLIED (Dec 13, 2026)

The one failure recorded in this report — `tests/test_smpc.py::test_secure_aggregator_sums` — has been cured, at the founder's word (his "👍go ahead" answering the resting item, after the V4 push).

- **The fault, restated:** the pasted test submitted raw integers (`[100, 200]`, …) as if they were pre-encoded shares input, while `SecureAggregator.aggregate()` always decodes by SCALE = 10⁶. The correctly reconstructed sum of 900 therefore read back as 0.0009. The Shamir math underneath was never in doubt — the round-trip test and the live federation proof both round-tripped through `encode_vector` correctly.
- **The cure (minimal, test-side, declared):** in `tests/test_smpc.py` only — `encode_vector` added to the import from `ncs.federation.smpc`, and each client's plain vector is now wrapped in `encode_vector(...)` before `submit_shares(...)`, following the package's own convention that shares carry encoded values. No assertion changed (the expected sums remain 900 and 1200), and **no library code was touched**.
- **Result:** the full suite across all four versions now runs **32 passed, 0 failed** (V3's own set: 23/23). The staircase is fully green, and this cured state is what the public repo now carries.
