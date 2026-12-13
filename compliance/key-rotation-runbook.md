# Key Rotation Runbook

## Schedule
- **Vault encryption keys**: quarterly (or immediately on suspected compromise)
- **JWT secret**: monthly
- **Federation client keys**: biannual

## Procedure
1. Operator calls `POST /admin/keys/rotate` with dual-control token.
2. KeyManager writes new key, moves old key to `.prev` grace sidecar.
3. `grace_until = now + 24h` — old key still decrypts, new key is used for writes.
4. After grace period, run `POST /admin/keys/finalize` to shred `.prev`.
5. Audit log records rotation event with hash-chain proof.

## Verification
- `POST /admin/audit/verify` must return `true`.
- All `vault.points[].hash` remain retrievable (they're content-addressed).
