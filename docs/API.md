# API

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Liveness |
| POST | `/events` | Ingest an event through full pipeline |
| GET | `/verdicts` | List recent threat verdicts |
| GET | `/vault/points` | List immutable recovery points |
| POST | `/vault/snapshot` | Create a new recovery point |
