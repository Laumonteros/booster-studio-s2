from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import run_yyc_benchmarks as driver


class BenchmarkDriverTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.checkout = self.root / "cover"
        self.output, self.work = self.root / "output", self.root / "work"
        self.output.mkdir()
        self.package = self.root / "cover.agent"
        self.opponent = self.root / "sparring.agent"
        self.calls = []

    def run_cli(self, *options):
        argv = ["driver", "--output", str(self.output), "--work", str(self.work), *map(str, options)]
        with patch.object(driver.sys, "argv", argv), redirect_stdout(StringIO()):
            driver.main()

    def run_batch(self, command, cwd):
        def value(flag):
            return command[command.index(flag) + 1]

        batch = value("--batch")
        indices = list(map(int, command[command.index("--match-indices") + 1:])) if "--match-indices" in command else list(
            range(1, int(value("--matches")) + 1)
        )
        self.calls.append((batch, cwd, Path(command[2]), command[3:], indices))
        rows = [dict(match=f"match-{index:02}", regular_seconds=600, end_reason="time_expired",
                     side="home" if index % 2 else "away",
                     status="failed" if batch == "cover-vs-yyc" and index == 2 else "finished")
                for index in indices]
        directory = self.output / batch
        directory.mkdir()
        (directory / "summary.json").write_text(json.dumps(rows))
        return CompletedProcess(command, int(any(row["status"] != "finished" for row in rows)))

    def test_sequential_cohorts_retry_before_using_default_sample(self):
        with patch.object(driver.subprocess, "run", side_effect=self.run_batch):
            self.run_cli("--cohort", "cover-vs-yyc", self.checkout, self.package, self.opponent,
                         "--cohort", "cover-vs-sample", self.checkout, self.package)
        self.assertEqual([call[0] for call in self.calls],
                         ["cover-vs-yyc", "cover-vs-yyc-retry-01", "cover-vs-sample"])
        harness = Path(driver.__file__).resolve().with_name("run_team_batch.py")
        for _, cwd, script, options, _ in self.calls:
            self.assertEqual((cwd, script), (self.checkout, harness))
            self.assertEqual(options[options.index("--workers") + 1], "1")
            self.assertEqual(options[options.index("--package") + 1], str(self.package))
        for _, _, _, options, _ in self.calls[:2]:
            self.assertEqual(options[options.index("--opponent-package") + 1], str(self.opponent))
        self.assertNotIn("--opponent-package", self.calls[2][3])
        all_slots = list(range(1, 17))
        self.assertEqual([call[4] for call in self.calls], [all_slots, [2], all_slots])
        for label in ("cover-vs-yyc", "cover-vs-sample"):
            rows = json.loads((self.output / label / "consolidated-summary.json").read_text())
            self.assertEqual([r["match"] for r in rows], [f"match-{i:02}" for i in all_slots])
            self.assertTrue(all(r["status"] == "finished" for r in rows))
            self.assertEqual(rows[1]["batch"], f"{label}-retry-01" if label.endswith("yyc") else label)

    def test_legacy_cli_still_uses_each_checkout_harness(self):
        pr24 = self.root / "pr24"
        with patch.object(driver.subprocess, "run", side_effect=self.run_batch):
            self.run_cli("--main-checkout", self.checkout, "--pr24-checkout", pr24,
                         "--main-package", self.package, "--pr24-package", self.root / "pr24.agent",
                         "--opponent-package", self.opponent)
        self.assertEqual([(label, cwd, harness) for label, cwd, harness, _, _ in self.calls], [
            ("main-vs-yyc", self.checkout, self.checkout / "scripts/run_team_batch.py"),
            ("pr24-vs-yyc", pr24, pr24 / "scripts/run_team_batch.py"),
        ])

    def test_missing_cohort_configuration_does_not_launch(self):
        stderr = StringIO()
        with redirect_stderr(stderr), patch.object(driver.subprocess, "run") as run:
            for options in [(), ("--cohort", "cover-vs-yyc", self.checkout)]:
                with self.subTest(options=options), self.assertRaises(SystemExit) as raised:
                    self.run_cli(*options)
                self.assertEqual(raised.exception.code, 2)
            run.assert_not_called()
        self.assertIn("provide --cohort or all of", stderr.getvalue())
        self.assertIn("--cohort requires LABEL CHECKOUT PACKAGE", stderr.getvalue())
