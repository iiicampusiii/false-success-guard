"""CLI contract: exit codes are the point of this tool. Written first: these were red before fsg existed."""

import json
import os
import subprocess
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_cli(*args):
    env = dict(os.environ, PYTHONPATH=REPO_ROOT)
    return subprocess.run(
        [sys.executable, "-m", "fsg", *args],
        capture_output=True, text=True, cwd=REPO_ROOT, env=env,
    )


def write_report(path, claim, effects):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"run": claim, "effects": effects}, fh)
    return path


GOOD = {"status": "completed", "exit_code": 0, "finished": True, "stdout": "", "stderr": ""}
GOOD_EFFECT = {"name": "marker", "ok": True, "detail": "exit 0"}


class TestCliExitCodes(unittest.TestCase):
    def test_exit_zero_on_good_report(self):
        with tempfile_dir() as d:
            p = write_report(os.path.join(d, "run.json"), GOOD, [GOOD_EFFECT])
            r = run_cli("verify", "--report", p)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("PASS", r.stdout)

    def test_exit_one_on_false_success(self):
        with tempfile_dir() as d:
            p = write_report(os.path.join(d, "run.json"), dict(GOOD, exit_code=1), [GOOD_EFFECT])
            r = run_cli("verify", "--report", p)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("FAIL", r.stdout)

    def test_exit_three_when_unverified(self):
        with tempfile_dir() as d:
            p = write_report(os.path.join(d, "run.json"), GOOD, [])
            r = run_cli("verify", "--report", p)
            self.assertEqual(r.returncode, 3, r.stdout)
            self.assertIn("UNVERIFIED", r.stdout)

    def test_allow_unverified_flag_turns_it_into_pass(self):
        with tempfile_dir() as d:
            p = write_report(os.path.join(d, "run.json"), GOOD, [])
            r = run_cli("verify", "--report", p, "--allow-unverified")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("PASS", r.stdout)

    def test_missing_report_exits_four(self):
        r = run_cli("verify", "--report", "/nonexistent/run.json")
        self.assertEqual(r.returncode, 4)

    def test_malformed_json_exits_four(self):
        with tempfile_dir() as d:
            p = os.path.join(d, "run.json")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("{not json")
            r = run_cli("verify", "--report", p)
            self.assertEqual(r.returncode, 4)

    def test_json_output_is_machine_readable(self):
        with tempfile_dir() as d:
            p = write_report(os.path.join(d, "run.json"), dict(GOOD, exit_code=2), [GOOD_EFFECT])
            r = run_cli("verify", "--report", p, "--json")
            self.assertEqual(r.returncode, 1)
            data = json.loads(r.stdout)
            self.assertEqual(data["status"], "FAIL")
            self.assertFalse(data["ok"])
            self.assertTrue(data["reasons"])

    def test_effect_subcommand_records_failure_and_verify_flags_it(self):
        with tempfile_dir() as d:
            p = write_report(os.path.join(d, "run.json"), GOOD, [GOOD_EFFECT])
            r = run_cli("effect", "--report", p, "--name", "marker", "--", "sh", "-c", "exit 3")
            self.assertEqual(r.returncode, 0, r.stderr)  # recording a probe is not the verdict
            r2 = run_cli("verify", "--report", p)
            self.assertEqual(r2.returncode, 1)
            self.assertIn("marker", r2.stdout)

    def test_effect_preserves_a_double_dash_inside_the_command(self):
        with tempfile_dir() as d:
            p = write_report(os.path.join(d, "run.json"), GOOD, [GOOD_EFFECT])
            code = "import sys; raise SystemExit(0 if '--' in sys.argv[1:] else 1)"
            r = run_cli("effect", "--report", p, "--name", "dash", "--",
                        sys.executable, "-c", code, "--")
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(p, encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertTrue(data["effects"][-1]["ok"])


def tempfile_dir():
    import tempfile
    return tempfile.TemporaryDirectory()


if __name__ == "__main__":
    unittest.main()