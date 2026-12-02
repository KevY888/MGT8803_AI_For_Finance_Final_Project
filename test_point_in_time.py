"""Leakage tests for the point-in-time backtest."""
import copy
import unittest

import pandas as pd

import covenant_engine as engine
import point_in_time as pit


class PointInTime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cf = engine.fetch_companyfacts(16732)
        cls.result = pit.backtest("CPB", cls.cf)

    def test_filtered_data_has_no_future_filings(self):
        for as_of in self.result["knowledge_date"].dropna():
            facts = pit.facts_as_of(self.cf, as_of)["facts"]["us-gaap"]
            latest = max(f["filed"] for node in facts.values() for f in node["units"]["USD"])
            self.assertLessEqual(latest, as_of)

    def test_knowledge_date_follows_period_end(self):
        usable = self.result.dropna(subset=["knowledge_date"])
        self.assertTrue((pd.to_datetime(usable["knowledge_date"]) > pd.to_datetime(usable["period_end"])).all())

    def test_future_restatement_cannot_change_past_result(self):
        row = self.result.dropna(subset=["leverage_pit"]).iloc[8]
        changed = copy.deepcopy(self.cf)
        facts = changed["facts"]["us-gaap"]["OperatingIncomeLoss"]["units"]["USD"]
        target = [f for f in facts if f["end"] == row["period_end"] and f.get("form") in pit.FORMS]
        for fact in target:
            facts.append({**fact, "val": fact["val"] * 5, "filed": "2099-01-01"})
        as_of = pit.knowledge_date(changed, row["period_end"])
        known = engine.compute_from_facts("CPB", pit.facts_as_of(changed, as_of))
        leaked = engine.compute_from_facts("CPB", changed)
        self.assertAlmostEqual(known.loc[row["period_end"], "net_leverage"], row["leverage_pit"])
        self.assertNotAlmostEqual(leaked.loc[row["period_end"], "net_leverage"], row["leverage_pit"], places=2)

    def test_midpoint_engine_is_unchanged(self):
        old = pd.read_csv(engine.HERE / "output" / "covenant_results_full.csv", index_col=0)
        new = pd.concat([engine.compute("CPB", 16732), engine.compute("CL", 21665)])
        self.assertLess(abs(old["net_leverage"].values - new["net_leverage"].values).max(), 1e-9)
        self.assertTrue((old["status"].values == new["status"].values).all())


if __name__ == "__main__":
    unittest.main(verbosity=2)
