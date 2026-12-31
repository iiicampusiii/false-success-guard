"""Verdict logic for false-success-guard.

A run is a claim (status, exit code, finished flag). Work is evidence (named effects).
A claim is accepted only when it is a clean completion and every effect is true.
"""

from __future__ import annotations

from dataclasses import dataclass, field

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_UNVERIFIED = 3
EXIT_USAGE = 4


@dataclass
class Verdict:
    ok: bool
    exit_code: int
    status: str
    reasons: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


def evaluate(claim, effects, allow_unverified: bool = False) -> Verdict:
    """Return a Verdict. Pure: no I/O, no globals, no network."""
    reasons: list = []
    warnings: list = []

    if not isinstance(claim, dict):
        return Verdict(False, EXIT_USAGE, "FAIL", ["claim must be a JSON object"], warnings)

    status = claim.get("status")
    if status == "interrupted":
        reasons.append('run is interrupted (status="interrupted") but was reported as finished')

    if claim.get("finished", True) is False:
        reasons.append("run has not finished (finished=false)")

    exit_code = claim.get("exit_code")
    if exit_code is not None:
        if isinstance(exit_code, bool) or not isinstance(exit_code, int):
            return Verdict(False, EXIT_USAGE, "FAIL", ["exit_code must be an integer or null"], warnings)
        if exit_code != 0:
            reasons.append(f"non-zero exit code {exit_code}")

    if not isinstance(effects, list):
        return Verdict(False, EXIT_USAGE, "FAIL", ["effects must be a JSON array"], warnings)

    if not effects:
        if reasons:
            reasons.append("no effect evidence, and the claim is already defective")
            return Verdict(False, EXIT_FAIL, "FAIL", reasons, warnings)
        if allow_unverified:
            warnings.append("no effect evidence; success accepted by --allow-unverified")
            return Verdict(True, EXIT_PASS, "PASS", reasons, warnings)
        reasons.append("no effect evidence: success is not verified")
        return Verdict(False, EXIT_UNVERIFIED, "UNVERIFIED", reasons, warnings)

    for eff in effects:
        if not isinstance(eff, dict):
            reasons.append("effect is not a JSON object")
            continue
        name = str(eff.get("name", "<unnamed>"))
        if "ok" not in eff:
            reasons.append(f"effect '{name}' has no result (ok field missing)")
        elif eff.get("ok") is not True:
            reasons.append(f"effect '{name}' failed ({eff.get('detail', 'no detail')})")

    if reasons:
        return Verdict(False, EXIT_FAIL, "FAIL", reasons, warnings)
    return Verdict(True, EXIT_PASS, "PASS", reasons, warnings)