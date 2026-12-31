import io
import unittest
import subprocess
import sys
from pathlib import Path
from framebudget import read_frames, summarize, compare

class FrameBudgetTests(unittest.TestCase):
    def test_frame_metrics_weighted_fps(self):
        m = summarize([10, 20, 30, 40])
        self.assertEqual(m.samples, 4)
        self.assertEqual(m.fps, 40)
        self.assertEqual(m.median_ms, 25)
        self.assertEqual(m.p95_ms, 40)

    def test_reject_nonpositive_and_nonfinite(self):
        for value in ("0", "-1", "NaN", "inf", "bad"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    read_frames(io.StringIO("frame_ms\n" + value + "\n"))

    def test_reject_empty(self):
        with self.assertRaises(ValueError):
            summarize([])

    def test_csv_column_and_utf8_bom(self):
        self.assertEqual(read_frames(io.StringIO("\ufeff,timing\n1,16.5\n2,20\n"), "timing"), [16.5, 20])

    def test_thresholds_and_direction(self):
        result = compare([20]*20, [25]*20, min_fps=30, max_p95_ms=30)
        self.assertTrue(result["passes"])
        self.assertAlmostEqual(result["fps_change_pct"], -20)
        self.assertAlmostEqual(result["p95_change_pct"], 25)

    def test_absolute_threshold_fail(self):
        self.assertFalse(compare([20]*20, [60]*20)["passes"])

    def test_short_capture_is_labeled(self):
        self.assertTrue(summarize([16.67]*5).short_capture)

    def test_missing_column(self):
        with self.assertRaises(ValueError):
            read_frames(io.StringIO("seconds\n1\n"))

    def test_cli_exit_codes(self):
        root = Path(__file__).resolve().parents[1]
        cli = [sys.executable, str(root / "framebudget.py")]
        paths = [str(root / "examples" / x) for x in ("baseline.csv", "candidate.csv")]
        result = subprocess.run(cli + paths, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn('"passes": true', result.stdout)
        result = subprocess.run(cli + paths[::-1], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        result = subprocess.run(cli + ["nonexistent.csv"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)

if __name__ == "__main__":
    unittest.main()
