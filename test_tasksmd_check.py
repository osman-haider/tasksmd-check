import unittest

from tasksmd_check import STATES_LINE, check

GOOD = f"""# TASKS.md

## Requirements [1/2]

  {STATES_LINE}
  - Contact form: BUILT - sent a test message, a row appeared - closed 2026-08-20 14:09 UTC
  - Gallery refresh: OPEN

## Done

2026-08-20 14:12 UTC - Contact form shipped
  - What changed: added the form.

## Knowledge

- Email is an email field.
"""


def messages(text):
    return [m for _, m in check(text)]


class CheckTest(unittest.TestCase):
    def test_good_file(self):
        self.assertEqual(messages(GOOD), [])

    def test_wrong_count(self):
        self.assertIn("count says", messages(GOOD.replace("[1/2]", "[2/2]"))[0])

    def test_built_without_evidence(self):
        bad = GOOD.replace("BUILT - sent a test message, a row appeared - closed", "BUILT - closed")
        self.assertIn("BUILT clause names no evidence", messages(bad))

    def test_section_order(self):
        self.assertIn("sections are repeated or out of order", messages(GOOD + "\n## Done\n"))

    def test_bad_stamp(self):
        self.assertIn("entry stamp", messages(GOOD.replace("14:12 UTC -", "14:12 PKT -"))[0])

    def test_secret(self):
        self.assertIn("looks like a credential value", messages(GOOD + "- token: abcd1234efgh5678\n"))


if __name__ == "__main__":
    unittest.main()
