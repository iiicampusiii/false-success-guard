# false-success-guard

Refuse to accept a success claim that no independent effect proves.

A run that exits 0, or reports "Ready", or delivers no error, has not shown that
the work happened. This tool makes the operator state what would prove it, and
refuses the claim when nothing does.

## Problem

When a wrapper or a runner reports success without doing the work, nobody is told:

- [anthropics/claude-code#90659](https://github.com/anthropics/claude-code/issues/90659) —
  the completion notification reported "exit code 0" for a command that genuinely
  failed partway through.
- [openai/codex#50333](https://github.com/openai/codex/issues/50333) — a wrapper
  "returns exit code 0, even though the requested remote command did not execute."
- [NousResearch/hermes-agent#84207](https://github.com/NousResearch/hermes-agent/issues/84207) —
  an interrupted turn delivered zero feedback, so "the session appears dead and the
  user must re-ping it."
- [n8n-io/n8n#26797](https://github.com/n8n-io/n8n/issues/26797) — the pod stayed
  Ready and `/healthz` returned `{"status":"ok"}` while the app never fully started.

The failure is not a missing error message. It is that the same signal that means
"done" is produced by the layer that may not have done the work.

## What it does

`fsg` takes a **claim** (status, exit code, finished flag) and a list of **effects**
(independent probes that must be true for the work to have happened). It passes
only when the claim is a clean completion and every effect is true.

| Situation | Result | Exit |
| --- | --- | --- |
| exit 0, finished, every effect true | `PASS` | 0 |
| non-zero exit | `FAIL` naming the code | 1 |
| `status: interrupted` reported as finished | `FAIL` | 1 |
| `finished: false` | `FAIL` | 1 |
| an effect is false, or has no `ok` | `FAIL` naming the effect | 1 |
| no effects declared | `UNVERIFIED` | 3 |
| no effects, `--allow-unverified`, claim clean | `PASS` with a warning | 0 |
| no effects, `--allow-unverified`, claim defective | `FAIL` | 1 |
| missing/malformed report | usage error | 4 |

`--allow-unverified` is an explicit override for the empty-effects case only. It
never turns a defective claim into a pass.

## Quickstart (verified)

From the repository root:

```sh
mkdir -p /tmp/fsg-demo && cd /tmp/fsg-demo
cat > run.json <<'JSON'
{"run": {"status": "completed", "exit_code": 0, "finished": true}, "effects": []}
JSON
export PYTHONPATH=/path/to/false-success-guard

python3 -m fsg verify --report run.json; echo "exit=$?"
python3 -m fsg effect --report run.json --name marker -- test -f /tmp/fsg-demo/deploy.done; echo "exit=$?"
python3 -m fsg verify --report run.json; echo "exit=$?"
touch /tmp/fsg-demo/deploy.done
python3 -m fsg effect --report run.json --name marker -- test -f /tmp/fsg-demo/deploy.done
python3 -m fsg verify --report run.json; echo "exit=$?"
```

Observed output:

```
$ python3 -m fsg verify --report run.json
UNVERIFIED
  - no effect evidence: success is not verified
exit=3

$ python3 -m fsg effect --report run.json --name marker -- test -f /tmp/fsg-demo/deploy.done
effect 'marker' recorded: FAILED (exit 1)
recording is not the verdict - run `fsg verify`
exit=0

$ python3 -m fsg verify --report run.json
FAIL
  - effect 'marker' failed (exit 1)
exit=1

$ touch /tmp/fsg-demo/deploy.done
$ python3 -m fsg effect --report run.json --name marker -- test -f /tmp/fsg-demo/deploy.done
effect 'marker' recorded: ok (exit 0)
recording is not the verdict - run `fsg verify`
$ python3 -m fsg verify --report run.json
PASS
exit=0

$ python3 -m fsg verify --report run.json --json
{"status": "PASS", "ok": true, "exit_code": 0, "reasons": [], "warnings": []}
```

Note the second block: recording a failed probe exits 0, because recording is not
the verdict. `fsg verify` is the verdict.

## Install

```sh
python3 -m pip install .
```

Or run it from a checkout without installing: `PYTHONPATH=. python3 -m fsg ...`

Requires Python 3.9+ and nothing else. No network, no API key, no dependencies.

## CLI

```
fsg verify --report run.json [--allow-unverified] [--json]
fsg effect --report run.json --name NAME -- CMD...
```

- `verify` prints `PASS`, `FAIL` or `UNVERIFIED` and one line per reason. With
  `--json`, the verdict is JSON on stdout and human text goes to stderr.
- `effect` runs `CMD` as an argument vector (no shell) and records
  `ok = (exit code == 0)` under `NAME`. Exit 0 once recorded, even if the probe
  failed; run `verify` for the verdict.

Report format:

```json
{
  "run": {"status": "completed", "exit_code": 0, "finished": true},
  "effects": [{"name": "marker", "ok": true, "detail": "exit 0"}]
}
```

## Library

```python
from fsg import evaluate

verdict = evaluate(
    {"status": "completed", "exit_code": 0, "finished": True},
    [{"name": "marker", "ok": True, "detail": "exit 0"}],
)
assert verdict.ok and verdict.status == "PASS"
```

`evaluate` is pure: no I/O, no globals, no network.

## What it does not do

- It does not run the work being reported. It verifies a report and its effects.
- It does not parse logs, tracebacks or prose. Only the structured claim and the
  effects it is given.
- It does not guess an effect. No effects means `UNVERIFIED`, not a silent pass.
- It does not treat stderr text as failure. The exit code and the effects decide.
- It cannot detect a lie in an effect the operator declared and that happens to be
  true. It closes the "success without evidence" gap, not every possible lie.

## Development

```sh
python3 -m unittest discover -s tests -v
```

20 tests. The suite was written first and ran red (7 failures, 2 errors, exit 1)
before the package existed, then green (exit 0). See `evidence/tests.txt`.

## License

MIT. See [LICENSE](LICENSE).

iiicamposiii