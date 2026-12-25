import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import analysis


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = analysis.load_and_validate(ROOT / "sales.csv")
        cls.con = analysis.build_database(cls.df)
        cls.results = analysis.run_queries(cls.con)

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_star_schema_keeps_every_order(self):
        count = self.con.execute("SELECT COUNT(*) FROM sales_view").fetchone()[0]
        self.assertEqual(count, len(self.df))

    def test_monthly_revenue_adds_up(self):
        expected = (self.df.quantity * self.df.unit_price).sum()
        self.assertEqual(self.results["monthly_trend"].running_total.iloc[-1], expected)

    def test_pareto_ends_at_100(self):
        self.assertEqual(self.results["product_pareto"].cumulative_pct.iloc[-1], 100.0)


if __name__ == "__main__":
    unittest.main()
