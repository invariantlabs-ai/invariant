import os
import tempfile
import unittest
import warnings

from invariant.analyzer import LocalPolicy


class TestEmptyPolicyWarning(unittest.TestCase):
    def test_empty_string_warns(self):
        with self.assertWarnsRegex(UserWarning, "Policy contains no rules"):
            policy = LocalPolicy.from_string("")
        self.assertEqual(len(policy.rule_set.rules), 0)

    def test_whitespace_only_file_warns_and_still_analyzes(self):
        with tempfile.NamedTemporaryFile(
            "w", suffix=".gr", delete=False
        ) as policy_file:
            policy_file.write("\n   \n")
            path = policy_file.name
        try:
            with self.assertWarnsRegex(UserWarning, "Policy contains no rules"):
                policy = LocalPolicy.from_file(path)
        finally:
            os.unlink(path)
        result = policy.analyze([{"role": "assistant", "content": "hello"}])
        self.assertEqual(len(result.errors), 0)

    def test_policy_with_rules_does_not_warn(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            policy = LocalPolicy.from_string(
                'raise "blocked" if:\n'
                "    (msg: Message)\n"
                '"hello" in msg.content\n'
            )
        self.assertEqual(len(policy.rule_set.rules), 1)
        self.assertEqual(
            [w for w in caught if "no rules" in str(w.message)], []
        )


if __name__ == "__main__":
    unittest.main()
