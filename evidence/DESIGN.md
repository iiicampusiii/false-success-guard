# DESIGN — false-success-guard

## What it does
`fsg` judges whether a finished run really did the work, from two separate inputs:

- a **claim** (what the runner reported): status, exit code, finished flag, optional stdout/stderr;
- **effects** (independent probes that must be true for the work to have happened): each is a named check with a boolean result, e.g. `{"name": "marker", "ok": true, "detail": "exit 0"}`.

It returns PASS only when the claim is a clean completion AND every effect is true. A zero exit code alone is never enough.

## Rules (the whole behaviour, nothing hidden)
1. Malformed claim (not an object) → FAIL, exit 4 (usage/data error).
2. `status == "interrupted"` → FAIL, exit 1, even when the reported exit code is 0.
3. `finished == false` → FAIL, exit 1.
4. `exit_code != 0` (when present) → FAIL, exit 1.
5. No effects, or an empty effects list → UNVERIFIED, exit 3. A success claim with nothing to check against is not a pass.
6. Any effect with `ok` false, or with no boolean `ok` at all → FAIL, exit 1, naming the effect.
7. Otherwise → PASS, exit 0.

`--allow-unverified` is an explicit operator override for rule 5: it turns UNVERIFIED into PASS with a warning, and the warning is printed. It never converts a rule 1-4 or 6 failure into a pass.

## CLI
- `fsg verify --report run.json [--allow-unverified] [--json]`
  Prints `PASS`/`FAIL`/`UNVERIFIED` and the reasons, exits 0/1/3/4. With `--json` the verdict is machine-readable on stdout and all human text goes to stderr.
- `fsg effect --report run.json --name NAME -- CMD...`
  Runs `CMD` (argument vector, no shell) and appends/updates the effect named `NAME` with `ok = (exit code == 0)` and a short detail. A leading `--` is the option delimiter and is not part of the command; any later `--` is passed through unchanged. Exit 4 if the report is missing or has no `run` object. It exits 0 once the probe is recorded even when the probe failed, because recording a probe is not the verdict; run `fsg verify` for the verdict.

## What it explicitly does NOT do
- It does not execute the work being reported. It verifies a report and its effects; it does not deploy, build or repair anything.
- It does not parse logs, tracebacks or prose for errors. Only the structured claim and the effects it is given.
- It does not guess an effect. If the operator supplies no effects, the answer is UNVERIFIED (or PASS-with-warning under the explicit override), never a silent pass.
- It does not treat stderr text as failure. stderr is informational only; the exit code and the effects decide.
- It does not contact any network service, and it does not store the report anywhere but the path given.

## Why this is honest
The bug in the evidence is that "success" was read from the layer that performed or wrapped the work, so a wrapper could return 0 while nothing ran. The fix is a structural one: success must be claimed twice, once by the runner and once by an independent check that can only be true if the work happened. The tool does not claim to detect every lie — only the cases where the operator declared an effect and that effect is false, or where no effect was declared at all.

## Zero cost
Pure standard library Python 3.9+. No network, no API key, no billable service, no runtime token spend. Every test runs offline.