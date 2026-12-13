# Security

- **Zero-trust gate** blocks auto-execution of high-risk / high-novelty actions.
- **Immutable vault** uses read-only objects + append-only manifest.
- **Federated learning** applies Laplace noise (ε-DP) to client updates.
- **Air-gap flag** on `ImmutableVault` prevents non-manifest reads in prod.
- **JWT** secret must be rotated via `NCS_JWT_SECRET`.
