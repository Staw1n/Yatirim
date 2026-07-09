import unittest

import pandas as pd

from core.analyzer import analiz_et
from core.report import build_daily_summary


class FeatureTests(unittest.TestCase):
    def test_analiz_et_returns_technical_indicators(self):
        data = pd.DataFrame(
            {
                "Close": [10 + i * 0.1 for i in range(35)],
            }
        )

        result = analiz_et("ISMEN", data, "Close")

        self.assertTrue(result["veri_var"])
        self.assertIn("sma20", result)
        self.assertIn("rsi14", result)
        self.assertIsNotNone(result["sma20"])
        self.assertIsNotNone(result["rsi14"])

    def test_daily_summary_counts_assets(self):
        veriler = [
            {"kod": "A", "veri_var": True, "alim_bolgesinde": True},
            {"kod": "B", "veri_var": True, "alim_bolgesinde": False},
            {"kod": "C", "veri_var": False, "alim_bolgesinde": False},
        ]

        summary = build_daily_summary(veriler)

        self.assertEqual(summary["toplam"], 3)
        self.assertEqual(summary["alim_bolgesinde"], 1)
        self.assertEqual(summary["beklemede"], 1)


if __name__ == "__main__":
    unittest.main()
