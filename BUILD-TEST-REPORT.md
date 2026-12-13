# NCS — Build & Test Report

**Project:** National Cyber Shield & Recovery (NCS) — the code package Nick pasted in the main chat, Dec 13, 2026 (JST), as the engine room of the MULTI MODAL SMART CITY CYBER SHIELD.
**Built & tested:** Dec 13, 2026, at `~/workspace/national-cyber-shield/`
**Environment:** Python 3.12.3 (package requires ≥ 3.11), Linux VM.

---

## 1. Files laid out — 67 files

The full tree from the paste was created exactly as specified: root files (README.md, LICENSE, .gitignore, .env.example, Makefile, docker-compose.yml, pyproject.toml, requirements.txt), `config/` (2 files), `docs/` (4), `src/ncs/` (core 3 + `__init__`, ingestion 4, modalities 6, fusion 2, agents 5, recovery 3, federation 2, policy 1, api 3), `tests/` (conftest + 4 test modules + `__init__`), `deploy/` (2 Dockerfiles + 4 k8s manifests), `scripts/` (2).

Notes on the layout:
- `src/ncs/api/state.py` is included: the paste gives its full content (routes.py imports it) even though the tree listing at the top of the paste omits it. Without it the API cannot run.
- All `__init__.py` files are empty, except `src/ncs/__init__.py`, which carries `__version__ = "0.1.0"` exactly as pasted.

## 2. Install result — SUCCESS, no version swaps

`.venv` created at `~/workspace/national-cyber-shield/.venv`; `pip install -r requirements.txt` completed cleanly (exit 0). Every pinned version installed exactly as pinned, including: fastapi 0.111.0, uvicorn 0.30.1, pydantic 2.7.4, pydantic-settings 2.3.4, httpx 0.27.0, structlog 24.1.0, numpy 1.26.4, scikit-learn 1.5.0, networkx 3.3, pillow 10.3.0, aiosqlite 0.20.0, sqlalchemy 2.0.30, asyncpg 0.29.0, redis 5.0.6, cryptography 42.0.8, python-jose 3.3.0, passlib 1.7.4, pytest 8.2.2, pytest-asyncio 0.23.7, prometheus-client 0.20.0. **No pin was changed, swapped, or dropped.**

## 3. Pytest result — 6 passed, 0 failed

Command: `PYTHONPATH=src .venv/bin/pytest -v`

```
collected 6 items

tests/test_agents.py::test_pipeline_emits_verdict PASSED                 [ 16%]
tests/test_fusion.py::test_fusion_returns_attribution PASSED             [ 33%]
tests/test_ingestion.py::test_network_tap_emits PASSED                   [ 50%]
tests/test_recovery.py::test_vault_immutable PASSED                      [ 66%]
tests/test_recovery.py::test_twin_simulation PASSED                      [ 83%]
tests/test_recovery.py::test_policy_gate_blocks_high_risk PASSED         [100%]

======================== 6 passed, 2 warnings in 0.05s =========================
```

The 2 warnings are one repeated item: pydantic's `DeprecationWarning` that `datetime.datetime.utcnow()` is deprecated — it comes from the pasted code itself (`RawEvent.ts` default in `core/events.py`). A warning only, not a failure; the code was **not** changed.

(The paste's summary table says "5 test modules"; the package as pasted contains 4 test modules + conftest.py, holding 6 tests. All 6 pass.)

## 4. Live API proof — it runs end-to-end

Server started with `PYTHONPATH=src .venv/bin/uvicorn ncs.api.main:app` on port 8080, exercised, then stopped (confirmed down afterwards).

**GET /health** → `{"status":"ok"}`

**POST /events** with the package's own sample request
`{"source":"tap","modality":"network","payload":{"src":"10.0.1.13","dst":"10.0.2.15","port":443,"bytes":9000}}`
returned the full pipeline result:

- **Verdict:** severity **critical**, fused score **1.0**, novelty **0.357**, explanation `fused_risk=1.00 novelty=0.36 top_modality=threat_intel signals=1`. Both sample IPs are in the package's built-in IOC list, so the threat-intel modality fired at full strength (risk 1.0, attribution threat_intel = 1.0). The other processors scored at or below the detection agent's 0.05 signal filter on a first cold event (network graph cold-start, log model not yet bootstrapped, identity default posture) — that is the pasted code's own behaviour, reported as observed.
- **Plan (RecoveryPlanner):** two actions — `isolate_affected_hosts` and `restore_from_verified_pit` (target `latest_clean`) — with a digital-twin simulation: `isolated: []`, `restored: []`, `db_reachable: true`. (Honest note: the twin isolated nothing for this plan because its rule only isolates app nodes with out-degree 0, and in the seeded topology every app node has an edge to a database. The simulation ran and reported; it did not remove a node. This is the pasted logic working as written, flagged here rather than silently "improved".)
- **Execution (PolicyGate):** both actions **queued_for_human** — the zero-trust gate held exactly as designed:
  - `isolate_affected_hosts` → decision `human`, reason: `risk 1.00 > auto_max 0.35`
  - `restore_from_verified_pit` → decision `human`, reason: `restore_from_verified_pit requires human approval`

## 5. Vault proof

- **POST /vault/snapshot?label=build-test** → `{"hash":"5cd77cbca6e860514faa964dd3555f6c358ae6a652eaa75ba49f7ba385b99bf8"}`
- **GET /vault/points** → one point: that hash, label `build-test`, with timestamp.
- On disk at `data/vault/`: the object file is stored under its SHA-256 name with permissions `r--r--r--` (read-only — the WORM behaviour is real), and `manifest.jsonl` carries the append-only line. Content-addressing verified: the hash is the SHA-256 of the snapshot bytes.

## 6. Declared fixes and placeholders — complete list

**Code fixes: NONE.** No pasted logic was rewritten, patched, or "improved". Every source file is the paste's content as written.

Transcription-level items only:
- `src/ncs/api/state.py` written from the paste's own content block (see §1).
- The `Makefile` was written with real tab characters in its recipes (required for make to parse it).

Placeholders created because the tree names the files but the paste gives no content:
- `config/shield.yaml` — small placeholder with starter values mirroring `core/config.py` defaults. **No code in the package reads this file.**
- `config/logging.yaml` — small placeholder. **No code reads it**; logging is configured in code via structlog.
- `LICENSE` — contains a plain note that the license text is **to be decided by the founder**. No license was invented on his behalf.

## 7. Founding document

Nick's pasted package is preserved at `~/workspace/multimodal-smart-city-cyber-shield-vision/CODE-PACKAGE-NCS.md`. Honest note: that file reproduces every code/config file exactly (generated from the laid-out files), with the paste's prose framing summarised; a character-perfect reproduction of the entire chat paste is not claimed.

## 8. Honest limits

- **The sensors are simulators.** NetworkTap, EndpointProbe and CloudAudit generate random practice events; nothing here touches a real network, camera, or city system.
- **Execution is simulated.** The Executor only records "executed" for gate-approved actions; no real host is ever isolated or restored. In this live proof the gate in fact approved nothing — both actions waited for a human, as designed.
- **The ML is lightweight by design** (numpy attention, isolation forest, graph centrality) behind clean interfaces, exactly as the package's own closing note states.
- **Not tested here:** Docker / docker-compose / Kubernetes deployment (manifests are laid out as pasted, unrun), the federated aggregator service (code present, not started), and the seed/bootstrap scripts (the vault was instead proven live through the API).
- This is a working prototype skeleton that genuinely runs end-to-end — proven above — not a deployed national shield.
