"""Offline checks, including simulated HTTP scorer responses."""
import contextlib
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import challenge


class ChallengeTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.file = Path(directory.name) / "answers.json"
        self.keys = challenge.read("expected.json")
        self.file.write_text(json.dumps(self.keys["serial"]), encoding="utf-8")

    def call(self, *flags, submit=True):
        argv = ["challenge.py", *flags]
        if submit:
            argv += ["--answers", str(self.file)]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(io.StringIO()):
            try:
                challenge.main()
            except SystemExit as err:
                return err.code, out.getvalue()
        return 0, out.getvalue()

    def test_keys_and_all_single_errors(self):
        for case, key in self.keys.items():
            self.file.write_text(json.dumps(key), encoding="utf-8")
            status, report = self.call("--case", case, "--strict")
            self.assertEqual((status, json.loads(report)["matches"]), (0, 4))
            for task, right in key.items():
                for wrong in challenge.read("cases.json")["actions"]:
                    if wrong == right:
                        continue
                    with self.subTest(case=case, task=task, wrong=wrong):
                        self.file.write_text(json.dumps({**key, task:wrong}), encoding="utf-8")
                        status, report = self.call("--case", case, "--strict")
                        self.assertEqual((status, json.loads(report)["matches"]), (1, 3))

    def test_all_scores_and_legacy_output(self):
        key = self.keys["serial"]
        for correct in range(5):
            picks = {k:v if int(k) <= correct else
                     ("investigate" if v != "investigate" else "no_question")
                     for k,v in key.items()}
            self.file.write_text(json.dumps(picks), encoding="utf-8")
            old, report = self.call()
            new, same = self.call("--strict")
            self.assertEqual((old, new), (0, int(correct < 4)))
            self.assertEqual(report, same)
            self.assertEqual(json.loads(report)["matches"], correct)

    def test_missing_input_and_invalid_answers(self):
        self.assertEqual(self.call("--strict", submit=False)[0], 2)
        self.assertEqual(self.call(submit=False)[0], 0)
        self.file.unlink()
        self.assertEqual(self.call("--strict")[0], 2)
        key = self.keys["serial"]
        for bad in ["{", "null", "[]", '{"1":"no_question"}',
                    json.dumps({**key, "1":"other"}), json.dumps({**key, "5":"no_question"}),
                    '{"1":"no_question",' + json.dumps(key)[1:]]:
            self.file.write_text(bad, encoding="utf-8")
            self.assertEqual(self.call("--strict")[0], 2)

    def test_service_responses(self):
        good = json.loads(self.call()[1])
        rows = good["results"]
        with patch.object(challenge, "request", return_value=good):
            self.assertEqual(self.call("--online", "--strict")[0], 0)
        with patch.object(challenge, "request", side_effect=SystemExit("closed")):
            self.assertEqual(self.call("--online", "--strict")[0], 2)
        for bad in [{}, None, {**good,"matches":3}, {**good,"total":3},
                    {**good,"results":rows[:3]}, {**good,"results":[rows[0]]*4},
                    {**good,"results":[dict(rows[0],match=False), *rows[1:]]}]:
            with patch.object(challenge, "request", return_value=bad):
                self.assertEqual(self.call("--online", "--strict")[0], 2)
        self.file.write_text(json.dumps(self.keys["independent"]), encoding="utf-8")
        partial = json.loads(self.call()[1])
        with patch.object(challenge, "request", return_value=partial):
            self.assertEqual(self.call("--online", "--strict")[0], 1)
