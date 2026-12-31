"""Command line interface for false-success-guard."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

from .core import (
    EXIT_FAIL,
    EXIT_PASS,
    EXIT_USAGE,
    evaluate,
)


class ReportError(Exception):
    """The report is missing, unreadable or shaped wrongly."""


def load_report(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError as exc:
        raise ReportError(f"report not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ReportError(f"report is not valid JSON: {exc}") from exc
    if not isinstance(data, dict) or "run" not in data:
        raise ReportError("report must be a JSON object with a 'run' object")
    if not isinstance(data["run"], dict):
        raise ReportError("report 'run' must be a JSON object")
    effects = data.get("effects", [])
    if not isinstance(effects, list):
        raise ReportError("report 'effects' must be a JSON array")
    return data["run"], effects


def save_report(path, claim, effects):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"run": claim, "effects": effects}, fh, indent=2)
        fh.write("\n")


def cmd_verify(args):
    claim, effects = load_report(args.report)
    verdict = evaluate(claim, effects, allow_unverified=args.allow_unverified)
    if args.json:
        print(json.dumps({
            "status": verdict.status,
            "ok": verdict.ok,
            "exit_code": verdict.exit_code,
            "reasons": verdict.reasons,
            "warnings": verdict.warnings,
        }))
        for reason in verdict.reasons:
            print(f"reason: {reason}", file=sys.stderr)
        for warning in verdict.warnings:
            print(f"warning: {warning}", file=sys.stderr)
    else:
        print(verdict.status)
        for reason in verdict.reasons:
            print(f"  - {reason}")
        for warning in verdict.warnings:
            print(f"  ! {warning}")
    return verdict.exit_code


def cmd_effect(args):
    claim, effects = load_report(args.report)
    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        raise ReportError("no command given after --")
    try:
        proc = subprocess.run(command, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise ReportError(f"command not found: {exc.filename}") from exc
    detail = f"exit {proc.returncode}"
    stderr_tail = proc.stderr.strip().splitlines()
    if stderr_tail:
        detail += " stderr=" + stderr_tail[-1][:200]
    effects[:] = [e for e in effects if not (isinstance(e, dict) and e.get("name") == args.name)]
    effects.append({"name": args.name, "ok": proc.returncode == 0, "detail": detail})
    save_report(args.report, claim, effects)
    state = "ok" if proc.returncode == 0 else "FAILED"
    print(f"effect '{args.name}' recorded: {state} ({detail})")
    print("recording is not the verdict - run `fsg verify`")
    return EXIT_PASS


def build_parser():
    parser = argparse.ArgumentParser(
        prog="fsg",
        description="Refuse to accept a success claim that no effect proves.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    verify = sub.add_parser("verify", help="judge a run report against its effects")
    verify.add_argument("--report", required=True, help="path to the run report JSON")
    verify.add_argument("--allow-unverified", action="store_true",
                        help="accept a claim with no effect evidence (prints a warning)")
    verify.add_argument("--json", action="store_true", help="machine-readable verdict on stdout")
    verify.set_defaults(func=cmd_verify)

    effect = sub.add_parser("effect", help="run a probe and record it as an effect")
    effect.add_argument("--report", required=True, help="path to the run report JSON")
    effect.add_argument("--name", required=True, help="name of the effect")
    effect.add_argument("command", nargs=argparse.REMAINDER, help="command to run after --")
    effect.set_defaults(func=cmd_effect)

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ReportError as exc:
        print(f"fsg: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except KeyboardInterrupt:
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())