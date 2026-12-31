# ROADMAP

## Shipped

- Rule set: interrupted, not finished, non-zero exit, missing/false effect, no-effect unverified, explicit override.
- CLI: `verify` (text and `--json`) and `effect` (argument-vector probe, no shell).
- Exit codes 0/1/3/4, documented and tested.
- 20 tests, written red then green.

## Next

1. Multiple effects per probe with per-effect timeouts, so a hung probe fails loudly instead of blocking.
2. `--report-stream` to read a report from stdin, for wiring into existing runners.
3. An optional `--expect-exit` mode that accepts a non-zero code as contract (e.g. grep no match), still requiring an effect.
4. A small `fsg demo` that runs the quickstart end to end and exits non-zero on any drift.

## Explicitly not planned

- Parsing logs or prose for errors.
- Executing, deploying or repairing the work under report.
- Any network service, telemetry or account.