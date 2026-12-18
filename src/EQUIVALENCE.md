# Behavioral equivalence report

Overall: **FAILED** — proven means every evidence class below demonstrated equivalence; partial means some classes could not run (each states why); failed means at least one class demonstrated divergence.

| Evidence | Verdict | Detail |
|---|---|---|
| route_parity | FAILED | 94 of 94 legacy routes missing from the migrated app |
| qa_run | UNPROVEN | qa_status='error' (no durable run record) |
| keploy_replay | UNPROVEN | no recordings supplied (keploy_tests empty) — record the legacy app and pass the recordings path to prove request-level parity |
| behavior_diff | UNPROVEN | legacy origin: no serve command declared or derivable from the tree |

Evidence classes, weakest to strongest: `route_parity` is a lexical surface diff (nothing executed); `qa_run` executes and drives the migrated app only; `keploy_replay` replays recorded legacy interactions against the migrated app; `behavior_diff` runs both apps side by side against one request corpus. An UNPROVEN row is a statement that no verdict exists — it is never evidence of equivalence.
