# NCS — Build & Test Report V4

*Dec 13, 2026 (JST). Built under the founder's reversed order: "build V4 to
make it useful or else we will forget it" — superseding the earlier
"keep it or study" parking order. Measured numbers only; every cure, skip,
creation and deviation is declared. The V3 SMPC sum-test cure was NOT part of
this mission and was left exactly as it stands.*

Founding document: `CODE-PACKAGE-NCS-V4.md` in
`~/workspace/multimodal-smart-city-cyber-shield-vision/`, with
`STUDY-NOTES-V4.md` (the read-through that predicted this build's two
as-pasted failures — both predictions confirmed by the run). Prior reports:
`BUILD-TEST-REPORT.md` (V1), `BUILD-TEST-REPORT-V2.md` (V2),
`BUILD-TEST-REPORT-V3.md` (V3).

---

## Layout

31 files written/edited, the package laid out exactly as pasted except where
declared:

- `requirements-v4.txt` (verbatim on disk, torch/peft/transformers/medallion
  lines kept).
- Anchoring (new package): `src/ncs/anchoring/merkle.py`, `anchor.py`,
  `sealed_audit.py`, empty `__init__.py`.
- Federation (new): `src/ncs/federation/lora_client.py`,
  `lora_aggregator.py`, `poisoning.py`.
- Cyber range (new package): `src/ncs/cyberrange/topology.yaml`, `twin.py`,
  `tools.py`, `attacker.py`, `api.py`, empty `__init__.py`.
- TAXII (new package): `src/ncs/taxii/server.py`, `stix_builder.py`,
  `client.py`, empty `__init__.py`.
- Agent (new): `src/ncs/agents/anchored_executor.py` (as pasted, complete).
- Scripts: `scripts/run_anchored_audit.py`, `scripts/run_federated_lora.py`
  (as pasted); `scripts/run_cyberrange.py`, `scripts/run_taxii_server.py` —
  **declared creations:** the tree lists them, the paste gave no content;
  each is the faithful uvicorn launcher from the package's run instructions
  (cyberrange api on 8081, taxii server on 8082) with a header saying so.
- Tests: `tests/test_merkle.py`, `test_anchor.py`, `test_lora_fed.py`,
  `test_poisoning.py`, `test_cyberrange.py`, `test_taxii.py` (as pasted;
  `test_lora_fed.py` later received the declared test-side wiring fix —
  see Cure (b)).

**The orchestrator exception.** The package's Section 6
(`recovery/orchestrator.py (V4 additions)`) is a non-runnable sketch (study
finding g). It was NOT written over the working V3 file. Its intent is
implemented as a real module, `src/ncs/recovery/orchestrator_v4.py`:
`OrchestratorV4` subclasses `OrchestratorV3`, swaps in `AnchoredExecutor`
over a `SealedAuditLog`, and after `super().process()` builds the verdict's
STIX bundle, publishes it into the TAXII server's in-process `_objects` list,
and seals a `stix_published` entry. Declared wiring decisions:

1. The sealed log lives at `./data/audit_v4.log` with FileAnchor
   `./data/anchors_v4.jsonl` — not the sketch's `./data/audit.log`, which is
   the V2 compliance AuditLog's file; two formats on one path would corrupt
   both.
2. `api/state.py`'s `get_orchestrator` now builds `OrchestratorV4`.
   `OrchestratorV3` and the `Orchestrator` alias in
   `recovery/orchestrator.py` are untouched and still importable (the red-team
   harness still uses them).
3. The constructor keeps V3's `audit` parameter (the compliance AuditLog the
   V3 pipeline and `/admin/audit/verify` use) and takes the sealed log as a
   separate `sealed_audit` parameter/attribute, where the sketch reused the
   name `audit` for the SealedAuditLog.

Every new Python file passes `py_compile`.

## Install

Into the existing `.venv`: **stix2==3.0.1** and **taxii2-client==2.3.0**
installed (with stix2-patterns 2.1.2, antlr4-python3-runtime 4.13.2,
simplejson 4.3.0); **websockets downgraded 17.4 → 12.0** to the
requirements-v4 pin. **cryptography==42.0.8** and **networkx==3.3** were
already at their pins (no change). **PyYAML 6.0.4** was already present —
the twin's `yaml` import needed no install. **Declared skips:**
torch==2.3.1, peft==0.12.0, transformers==4.42.4 (the LoRA path runs its
designed HAS_PEFT fallback) and medallion==0.5.0 (never imported — the TAXII
server is hand-rolled FastAPI, study finding f). `requirements-v4.txt` on
disk keeps all lines verbatim.

## Tests AS PASTED (the six V4 files, before any cure)

```
PYTHONPATH=src .venv/bin/pytest <six V4 files> -v  →  7 passed, 2 failed  (9 tests)
```

- `test_merkle.py` — 2 passed.
- `test_anchor.py` — 2 passed (roundtrip + tamper detection).
- `test_poisoning.py` — 1 passed (ICS down-weights the outlier client).
- `test_taxii.py` — 1 passed.
- `test_cyberrange.py` — 1 passed, 1 failed.
- `test_lora_fed.py` — 1 failed.

**FAILED as pasted — exactly the study's two predictions:**

- `test_lora_fed.py::test_lora_round_produces_global_vector` —
  `assert len(result) > 0` fails with `len([]) == 0`. Each
  `LoRAFederatedClient` submitted shares to its own private
  `SecureAggregator`; the test's separate `LoRAAggregator` never received a
  share, and `SecureAggregator.aggregate()` returns `[]` when empty.
  (Study finding d, confirmed by execution.)
- `test_cyberrange.py::test_attacker_reaches_crown_jewel` —
  `crown_jewel_reached` is `False` after 20 steps. The attacker's forced
  first move `gw→fw1` hits `exploit()` → "no vuln" forever: the only
  vulnerability in the pasted topology sits on `fw1→app1`.
  (Study finding e, confirmed by execution.)

## Cures — minimal, authorised by "make it useful", each declared

**(a) Cyber-range topology** — `src/ncs/cyberrange/topology.yaml`, one line:
the `gw→fw1` edge gains `vuln: "CVE-2024-0000"`, so the attacker's forced
first step can succeed. Nothing else in the topology changed.

**(b) LoRA federation wiring** — the federation now shares ONE
`SecureAggregator`, as the design intends:
- `src/ncs/federation/lora_client.py`: `LoRAFederatedClient.__init__` gains
  an optional `aggregator` parameter; when omitted it builds its own, exactly
  as pasted (default behaviour unchanged).
- `scripts/run_federated_lora.py`: clients are constructed with
  `aggregator=agg.smpc`.
- `tests/test_lora_fed.py`: **TEST-SIDE WIRING FIX, declared loudly** — the
  two clients are now constructed sharing `agg.smpc`. No assertion was
  changed or weakened; the as-pasted failure is recorded above. The fix is
  also commented in the test file itself.

**(c) Cyber-range attacker determinism** — found during this build, not by
the study: with cure (a) in place, `test_attacker_reaches_crown_jewel`
passed in the V4-only run but **failed in the full-suite run**. Root cause,
in the pasted `attacker.py`: `_reason` iterates the `compromised` **set**
and returns the first successor of the first-listed node *without excluding
already-compromised destinations* — once `fw1→app1` was taken, most set
orderings re-issue that same no-op lateral move forever. Measured evidence:
under `PYTHONHASHSEED=0..5` the test failed 6/6 times; the one earlier pass
was a lucky process seed. Minimal cure, one added condition in
`cyberrange/attacker.py::_reason`: skip destinations already in
`self.twin.compromised` (commented in the file). After the cure the seed
sweep passes 6/6 and the test is deterministic.

No other pasted logic was changed.

## Tests after cures

```
V4 files:   PYTHONPATH=src .venv/bin/pytest <six V4 files>  →  9 passed, 0 failed
FULL SUITE: PYTHONPATH=src .venv/bin/pytest -v               →  31 passed, 1 failed  (32 tests)
```

Passed: all 6 V1 tests, all 6 V2 tests (incl. the cured GAT), 10 of 11 V3
tests, all 9 V4 tests.

**The one failure is pre-existing and was NOT touched, per orders:**

- `tests/test_smpc.py::test_secure_aggregator_sums` (V3) — `result[0]` is
  0.0009 against an expected 900: the pasted test submits raw integers while
  the aggregator decodes by 10⁶. The scale-convention mismatch documented in
  the V3 report; its cure still awaits the founder's word.

Only warnings: pydantic `datetime.utcnow()` deprecations, from the pasted
code itself, as in V1–V3.

## Proofs (measured)

### (1) Anchored audit — `scripts/run_anchored_audit.py`

Run against a fresh `./data/audit_v4.log` + `./data/anchors_v4.jsonl`
(removed first — the log is single-session by design, study finding b):

```
{'valid': True, 'entries': 12,
 'checkpoint': {'checkpoint': {'seq': 12,
   'root': '54c3c3e7ea2ea0c1773d8cbc575a82806ab3d97354d1eb6bccef5b3c5c31c75d', ...},
  'proof': {'kind': 'file', ... same root ...}}}
```

12 demo entries hash-chained, sealed at every 5 and at `seal_now()`, the
final Merkle checkpoint anchored via FileAnchor, and `verify()` walks the
chain + checkpoint + anchor proof: **valid**.

### (2) Federated LoRA round — `scripts/run_federated_lora.py`

```
Global LoRA vector dim=64, mean=114313607637502751452571516272640.0000
```

Dimension 64, as designed after cure (b) — before the cure this printed an
empty aggregation. **Declared honestly:** the mean is astronomically large
because the "updates" are zero-centred Laplace DP noise around a zero vector
(no peft/torch, so `_flatten_lora_weights()` returns 64 zeros): negative
coordinate sums wrap modulo the SMPC field prime P ≈ 1.7×10³⁸ and decode to
~10³². What is proven: three clients' shares now reach one aggregator and a
64-coordinate global vector round-trips through Shamir reconstruction. What
is not proven: anything about real adapter weights — there are none on this
machine.

### (3) Cyber range — uvicorn `ncs.cyberrange.api:app` on 8081

- `GET /state` → the six-node topology, nothing compromised,
  `crown_jewel_reached: false`.
- `POST /run` → trace: `move:gw->fw1` exploit (compromised fw1) →
  `fw1->app1`, `fw1->app2` lateral → `app1->db1` lateral →
  `loot:crown` (db1, is_crown_jewel true). Final state:
  **`crown_jewel_reached: true`**, compromised [app1, app2, db1, fw1],
  looted [db1].
- Server stopped; port 8081 confirmed free.

### (4) TAXII — uvicorn `ncs.taxii.server:app` on 8082

- `GET /taxii2/` → discovery document (title "NCS TAXII 2.1", default API
  root `/taxii2/ncs-api-root/`).
- A bundle built by `stix_builder.verdict_to_stix` for a sample CRITICAL
  verdict (indicator + attack-pattern, id
  `bundle--d3694f2e-8822-485f-80dc-5c495774a1fc`) was POSTed to
  `/taxii2/ncs-api-root/collections/ncs-verdicts/objects/` →
  `{"status": "success", "id": "bundle--d3694f2e-…"}` (id matches).
- `GET …/objects/` → the same bundle is in the collection.
- Server stopped; port 8082 confirmed free.

### (5) Main API, V4-wired — uvicorn `ncs.api.main:app` on 8080

- `GET /health` → `{"status":"ok","version":"2.0"}` — declared: the version
  string lives in `routes.py`, which V4 did not replace; the V4 change is
  the orchestrator behind it (state.py now builds `OrchestratorV4`).
- `POST /events` with the standard sample (`10.0.1.13 → 10.0.2.15`, both
  IOC-listed) → **severity CRITICAL, fused score 1.0, novelty 0.357,
  attribution threat_intel 1.0**, narrative again the debate consensus
  ("uncertain", 0.40 — the FallbackReasoner's voice, as in V3), and the
  **policy gate held both actions** (isolate_affected_hosts,
  restore_from_verified_pit) as `queued_for_human`. Zero actions executed,
  for the fourth version running.
- Sealed-log effect, measured on `./data/audit_v4.log`: **12 → 15 entries**.
  The 3 new entries are exactly the V4 wiring's work: 2×
  `action_queued_for_human` (sealed by the AnchoredExecutor) and 1×
  `stix_published` (`bundle--38d4cd67-f484-42a2-9d03-c22cb8c056d8`).
  **Declared:** the new entries' `seq` restarts at 1 — the API's
  `SealedAuditLog` is a fresh instance appending to proof (1)'s file, so
  the sealed chain forks across instances. That is study finding (b)
  (single-session design) manifesting live, reported as observed, not
  repaired — it is beyond this mission's minimal cures.
- Server stopped; port 8080 confirmed free. No server processes remain.

## Declared items — complete list

- Cures (a), (b), (c) above — the only changes to pasted logic/files, plus
  the two created launcher scripts and the `orchestrator_v4.py`
  implementation with its three declared wiring decisions. `test_lora_fed.py`
  was edited (wiring only, no assertion change) and says so in its own
  comments.
- NOT cured, by design of this mission: the V3 `test_secure_aggregator_sums`
  failure (left exactly as it stands); the SealedAuditLog single-session
  limitation (finding b — observed live in proof 5); the Merkle odd-leaf
  promotion (finding a — the root is self-consistent and tamper-evident, but
  it is Bitcoin-style promotion, not strict RFC 6962 splitting, so roots
  would not verify against a strict RFC 6962 verifier).
- Stubs remain stubs, as pasted: `OTSAnchor` and `BlockchainAnchor` return
  fabricated proofs (the EVM tx hash is the constant `"0x" + "ab" * 32`);
  only `FileAnchor` actually persists anything, and it persists to the same
  filesystem — a simulated external domain, per its own docstring.
- Skipped installs: torch, peft, transformers (HAS_PEFT fallback exercised
  instead — no real LoRA training, no real adapter weights), medallion
  (unused by the hand-rolled server). Installed-but-barely-exercised:
  stix2 is imported by `stix_builder` (HAS_STIX now True) but the builder
  still hand-builds dicts and never calls the library; taxii2-client is
  installed but nothing in the package imports it (the TAXII client uses
  httpx).
- The TAXII server remains the pasted simplification: in-memory objects, no
  envelope/pagination, no `added_after` filtering (its own client sends the
  parameter; the server ignores it). The STIX dicts are STIX-shaped, not
  stix2-validated (study finding f stands).
- The cyber-range attacker remains the deterministic fallback (`llm=None`);
  no LLM reasoned over the twin. The twin's default topology path is
  relative to the project root, so its tests/servers must run from there —
  as pasted.
- Not exercised: the cyber-range WebSocket trace (the HTTP /run path covers
  the same loop), the TAXII client against a live external feed, OTS/RFC-3161
  real anchoring, Docker/Kubernetes (V4 pasted no changes).

## Honest limits

V4 is now genuinely runnable end to end — anchored audit, LoRA federation
plumbing, ICS scoring, a working range scenario, STIX publication, and a
main API whose every gated action is sealed — but it remains a prototype
whose outward reaches are simulations: the "external" anchor is a file on
the same disk, the blockchain and OpenTimestamps anchors are labelled
stubs, the federated round aggregates DP noise around a zero vector, the
TAXII server holds objects in process memory, and the sealed audit chain
does not survive its own process restarts. What is proven: the Merkle
checkpoint math, the seal/verify round-trip including tamper detection,
the shared-aggregator federation round-trip at dimension 64, per-class ICS
scoring, a deterministic attacker reaching the crown jewel through the
modeled network, STIX bundle publication into a TAXII-shaped collection,
and — for the fourth version running — the zero-trust gate.

---

## ADDENDUM — SHARED PUBLICLY (Dec 13, 2026)

At the founder's order ("push it"), the V4 code, tests, scripts, and this
report were added to the public repository
**https://github.com/nickjaimes/NATIONAL-CYBER-SHIELD**, joining the
V1–V3 tree published earlier the same day. Published set: the full
current project tree as tested, including the three minimal declared
cures recorded above. Excluded, as with the first push: `.venv/`,
`data/` (vault snapshots, audit logs, encryption keys), caches, and any
`.env`. A secret scan of the V4 additions and changes ran before the
push; the repo README carries the V4 test record in short form.
