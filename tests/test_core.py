"""Core properties of the false-success verdict. Written first: these were red before fsg existed."""

import unittest

from fsg.core import evaluate


def good_claim(**over):
    claim = {"status": "completed", "exit_code": 0, "finished": True, "stdout": "", "stderr": ""}
    claim.update(over)
    return claim


def good_effect(name="marker"):
    return {"name": name, "ok": True, "detail": "exit 0"}


class TestPass(unittest.TestCase):
    def test_pass_when_exit_zero_finished_and_effect_ok(self):
        v = evaluate(good_claim(), [good_effect()])
        self.assertTrue(v.ok)
        self.assertEqual(v.exit_code, 0)
        self.assertEqual(v.status, "PASS")


class TestFalseSuccessIsRejected(unittest.TestCase):
    def test_fail_on_nonzero_exit(self):
        v = evaluate(good_claim(exit_code=1), [good_effect()])
        self.assertFalse(v.ok)
        self.assertEqual(v.exit_code, 1)
        self.assertEqual(v.status, "FAIL")

    def test_fail_when_interrupted_even_with_zero_exit(self):
        v = evaluate(good_claim(status="interrupted"), [good_effect()])
        self.assertFalse(v.ok)
        self.assertEqual(v.exit_code, 1)
        self.assertTrue(any("interrupted" in r for r in v.reasons))

    def test_fail_when_not_finished(self):
        v = evaluate(good_claim(finished=False), [good_effect()])
        self.assertFalse(v.ok)
        self.assertEqual(v.exit_code, 1)

    def test_fail_when_effect_failed_and_names_it(self):
        v = evaluate(good_claim(), [{"name": "marker", "ok": False, "detail": "exit 1"}])
        self.assertFalse(v.ok)
        self.assertTrue(any("marker" in r for r in v.reasons))

    def test_fail_when_effect_missing_ok_field(self):
        v = evaluate(good_claim(), [{"name": "marker", "detail": "exit 0"}])
        self.assertFalse(v.ok)

    def test_fail_on_malformed_claim(self):
        v = evaluate("not a dict", [good_effect()])
        self.assertFalse(v.ok)
        self.assertEqual(v.exit_code, 4)


class TestUnverifiedIsNotPass(unittest.TestCase):
    def test_unverified_when_no_effects(self):
        v = evaluate(good_claim(), [])
        self.assertFalse(v.ok)
        self.assertEqual(v.exit_code, 3)
        self.assertEqual(v.status, "UNVERIFIED")

    def test_empty_effects_list_is_unverified_not_pass(self):
        v = evaluate(good_claim(), [])
        self.assertEqual(v.status, "UNVERIFIED")

    def test_allow_unverified_passes_with_warning(self):
        v = evaluate(good_claim(), [], allow_unverified=True)
        self.assertTrue(v.ok)
        self.assertEqual(v.exit_code, 0)
        self.assertTrue(v.warnings)
        self.assertTrue(any("unverified" in w.lower() for w in v.warnings))

    def test_allow_unverified_does_not_rescue_nonzero_exit(self):
        v = evaluate(good_claim(exit_code=2), [], allow_unverified=True)
        self.assertFalse(v.ok)
        self.assertEqual(v.exit_code, 1)

    def test_allow_unverified_does_not_rescue_interrupted(self):
        v = evaluate(good_claim(status="interrupted"), [], allow_unverified=True)
        self.assertFalse(v.ok)
        self.assertEqual(v.exit_code, 1)


if __name__ == "__main__":
    unittest.main()