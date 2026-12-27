import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

import budget


class TestBudget(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "fixture.rbxmx"
        self.xml = Path(__file__).with_name("example.rbxmx").read_text(encoding="utf8")
        self.path.write_text(self.xml)

    def test_estimates(self):
        report = budget.inspect(self.path)
        self.assertEqual(report["average"], 48)
        self.assertEqual(report["long_life"], 72)
        self.assertEqual(report["emitters"][0]["path"], "/Wake/Foam")

    def test_disabled(self):
        self.path.write_text(self.xml.replace("true", "false"))
        self.assertEqual(budget.inspect(self.path)["long_life"], 0)

    def test_gate(self):
        for limit, code in [(71, 1), (72, 0)]:
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(budget.main([str(self.path), "--limit", str(limit), "--json"]), code)
                self.assertEqual(json.loads(out.getvalue())[0]["average"], 48)

    def test_reject(self):
        for xml in ["<bad/>", "<roblox", "<!DOCTYPE roblox><roblox/>",
                    self.xml.replace("48", "nan"), self.xml.replace("0.5", "2")]:
            self.path.write_text(xml)
            with redirect_stderr(io.StringIO()):
                self.assertEqual(budget.main([str(self.path)]), 2)
