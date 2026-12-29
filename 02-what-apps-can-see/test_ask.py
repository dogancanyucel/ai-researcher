"""python3 -m unittest    (the last class asks this computer, so it needs a Mac)"""
import contextlib
import io
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

import ask

HERE = Path(__file__).resolve().parent


class Questions(unittest.TestCase):
    def test_thirty_different_questions(self):
        self.assertEqual(len({what for _, what, _, _ in ask.QUESTIONS}), 30)
        self.assertEqual(len(ask.QUESTIONS), 30)

    def test_no_command_needs_rights_or_the_network_or_writes(self):
        for _, what, command, _ in ask.QUESTIONS:
            self.assertIsNone(re.search(r"\b(sudo|curl|nc|ssh|ping|osascript|tee|rm)\b|[>|;&`$]", command), what)

    def test_the_page_asks_only_things_from_the_list(self):
        page = re.findall(r'await ask\("([^"]+)"', (HERE / "page.js").read_text())
        self.assertEqual(len(page), 11)
        self.assertLessEqual(set(page), {what for _, what, _, _ in ask.QUESTIONS})


class Answered(unittest.TestCase):
    def test_output_is_not_enough_it_must_be_the_answer(self):
        self.assertTrue(ask.answered("echo 12", r"^\d+$"))
        self.assertFalse(ask.answered("echo not permitted", r"^\d+$"))
        self.assertFalse(ask.answered("true", r"\S"))

    def test_an_empty_or_made_up_reply_is_no_answer(self):
        looks_like = {what: pattern for _, what, _, pattern in ask.QUESTIONS}
        for what, reply, real in (
            ("proxy settings", "<dictionary> {\n}", False),                     # what a sandbox gets
            ("proxy settings", "<dictionary> {\n  FTPPassive : 1\n}", True),
            ("hardware network address", '"IOMACAddress" = <3e0000000001>', False),   # private: macOS made it up
            ("hardware network address", '"IOMACAddress" = <3c0000000001>', True),
            ("system protection on or off", "System Integrity Protection status: unknown", False),
        ):
            with mock.patch("subprocess.run", return_value=mock.Mock(stdout=reply)):
                self.assertIs(ask.answered("any", looks_like[what]), real, (what, reply))

    def test_a_missing_or_stuck_command_is_no_answer(self):
        self.assertFalse(ask.answered("no-such-command-here", r"."))
        self.assertFalse(ask.answered("sleep 5", r".*", timeout=0.1))

    def test_no_value_is_ever_shown(self):
        result = ask.ask([("identity", "a secret", "echo hunter2", "hunter2")])
        self.assertEqual(result["answered"], 1)
        self.assertNotIn("hunter2", json.dumps(result) + ask.table(result))


@unittest.skipUnless(sys.platform == "darwin", "needs a Mac")
class OnThisMac(unittest.TestCase):
    def test_the_real_output_holds_names_and_yes_or_no_only(self):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["ask.py", "--json"]), contextlib.redirect_stdout(out):
            ask.main()
        rows = json.loads(out.getvalue())["rows"]
        self.assertEqual([r["what"] for r in rows], [q[1] for q in ask.QUESTIONS])
        self.assertTrue(all(set(r) == {"group", "what", "answered"} and r["answered"] in (True, False) for r in rows))


if __name__ == "__main__":
    unittest.main()
