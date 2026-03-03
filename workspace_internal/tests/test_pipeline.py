import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import pipeline


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self._env_backup = dict(os.environ)
        os.environ["QUIVER_API_KEY"] = os.environ.get("QUIVER_API_KEY", "test_key")
        os.environ["GEMINI_API_KEY"] = os.environ.get("GEMINI_API_KEY", "test_key")
        os.environ.pop("TOP_K", None)
        pipeline.RATE_LIMIT_STATE["raised"] = False

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env_backup)
        pipeline.RATE_LIMIT_STATE["raised"] = False

    def test_s1_accepts_shell_keys_without_dotenv_file(self):
        with patch("pipeline.load_dotenv", return_value=False):
            status, _ = pipeline.segment_s1()
        self.assertFalse(status["env_loaded"])
        self.assertTrue(status["env_keys_ok"])
        self.assertTrue(status["deps_ok"])
        self.assertIn("loc_budget_ok", status)

    def test_s3_rejects_invalid_top_k_values(self):
        for bad in ("0", "-2", "abc"):
            os.environ["TOP_K"] = bad
            with self.assertRaises(RuntimeError):
                pipeline.segment_s3(["MSFT"])

    def test_s5_handles_empty_universe_safely(self):
        out = pipeline.segment_s5([], [])
        self.assertEqual(out["weights"], {})
        self.assertEqual(out["ann_return"], 0.0)
        self.assertEqual(out["ann_vol"], 0.0)
        self.assertEqual(out["sharpe"], 0.0)

    def test_pipeline_segments_produce_consistent_outputs(self):
        s2, _ = pipeline.segment_s2()
        self.assertGreaterEqual(s2["seed_count"], 1)

        s3, _ = pipeline.segment_s3(s2["seeds"])
        self.assertGreaterEqual(s3["expanded_count"], s3["min_stocks_target"])
        self.assertLessEqual(s3["expanded_count"], s3["max_stocks_target"])
        self.assertGreaterEqual(s3["sector_count"], s3["min_sectors_target"])

        s4, _ = pipeline.segment_s4(s3["expanded"])
        self.assertGreaterEqual(s4["hedge_count"], 1)

        s5 = pipeline.segment_s5(s3["expanded"], s4["hedges"])
        self.assertIn("weights", s5)
        stock_holdings = sum(1 for t in s5["weights"] if t in pipeline.COMPANY_SECTOR)
        self.assertGreaterEqual(stock_holdings, s3["min_stocks_target"])
        self.assertAlmostEqual(sum(s5["weights"].values()), 1.0, places=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
