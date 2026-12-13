# Architecture

Events flow: Ingestion → DetectionAgent (per-modality) → InvestigationAgent
(attention fusion + novelty) → RecoveryPlanner (digital-twin simulation) →
PolicyGate → Executor.

The ImmutableVault provides air-gapped, content-addressed, append-only
recovery points. DigitalTwin validates every plan before execution.

Federated learning (aggregator + client) enables cross-agency intelligence
sharing under ε-DP.
